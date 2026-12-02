import json
import logging
import uuid
from datetime import timedelta
from decimal import Decimal

import httpx
from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.db import DatabaseError, transaction
from django.utils import timezone
from google.genai.errors import APIError
from rest_framework.exceptions import APIException

from ai.gemini_client import GeminiNotConfigured
from ai.question_generator import generate_questions
from ai.response_parser import InvalidAIResponse
from profiles.models import CandidateProfile
from questions.models import Question
from resumes.models import ProcessingStatus, ResumeAnalysis
from .models import GenerationStatus, Interview, InterviewMode, InterviewReport, InterviewStatus

logger = logging.getLogger(__name__)


class InterviewConflict(APIException):
    status_code = 409
    default_detail = "Interview is not in the required state."
    default_code = "invalid_interview_state"


def candidate_context(interview):
    profile = CandidateProfile.objects.filter(user_id=interview.user_id).first()
    candidate = {}
    if profile:
        candidate = {
            "bio": profile.bio[:2000], "education": profile.education,
            "college": profile.college, "graduation_year": profile.graduation_year,
            "skills": profile.skills[:30],
            "projects": [json.dumps(project, ensure_ascii=False)[:1000] for project in profile.projects[:10]],
        }
    resume_analysis = None
    if interview.resume_id:
        analysis = ResumeAnalysis.objects.filter(resume_id=interview.resume_id, resume__user_id=interview.user_id,
                                                  analysis_status=ProcessingStatus.COMPLETED).first()
        if analysis:
            resume_analysis = {
                "summary": analysis.summary[:2000],
                **{name: [value[:1000] for value in getattr(analysis, name)[:20]]
                   for name in ("skills", "education", "experience", "projects")},
            }
    return {
        "configuration": {
            "role": interview.custom_role if interview.custom_role else interview.role,
            "experience_level": interview.experience_level,
            "interview_mode": interview.interview_mode,
            "category": interview.category,
            "difficulty": interview.difficulty,
            "total_questions": interview.total_questions,
        },
        "candidate_profile": candidate,
        "resume_analysis": resume_analysis,
    }


def generate_interview(interview_id, user):
    with transaction.atomic():
        interview = Interview.objects.select_for_update().get(pk=interview_id, user=user)
        if interview.status == InterviewStatus.READY:
            return interview
        if interview.status in (InterviewStatus.IN_PROGRESS, InterviewStatus.COMPLETED):
            raise InterviewConflict("Cannot generate questions after an interview has started.")
        stale_after = timedelta(seconds=max(settings.GEMINI_TIMEOUT_SECONDS * 2 + 30, 120))
        if (interview.status == InterviewStatus.GENERATING and interview.generation_started_at
                and interview.generation_started_at > timezone.now() - stale_after):
            return interview
        if interview.questions.exists():
            raise InterviewConflict("Questions already exist for this interview.")
        attempt = uuid.uuid4()
        interview.status = InterviewStatus.GENERATING
        interview.generation_status = GenerationStatus.PROCESSING
        interview.generation_error = ""
        interview.generation_started_at = timezone.now()
        interview.generation_attempt = attempt
        interview.save(update_fields=["status", "generation_status", "generation_error", "generation_started_at", "generation_attempt"])

    try:
        generated = generate_questions(candidate_context(interview), interview.total_questions, interview.interview_mode)
        error = ""
    except GeminiNotConfigured:
        logger.exception("Gemini API key is not configured")
        generated, error = None, "not_configured"

    except InvalidAIResponse:
        logger.exception("Gemini returned an invalid question response")
        generated, error = None, "invalid_response"

    except (TimeoutError, httpx.TimeoutException):
        logger.exception("Gemini request timed out")
        generated, error = None, "timeout"

    except APIError as exc:
        logger.exception(
            "Gemini API error: code=%s, message=%s",
            getattr(exc, "code", None),
            str(exc)
        )
        generated = None
        error = (
            "quota_exceeded" if exc.code == 429
            else "timeout" if exc.code in (408, 504)
            else "provider_error"
        )

    except Exception:
        logger.exception("Unexpected question generation error")
        generated, error = None, "provider_error"

    try:
        with transaction.atomic():
            interview = Interview.objects.select_for_update().get(pk=interview_id, user=user)
            if interview.generation_attempt != attempt:
                return interview
            if error:
                interview.status = InterviewStatus.DRAFT
                interview.generation_status = GenerationStatus.FAILED
                interview.generation_error = error
            else:
                Question.objects.bulk_create([
                    Question(interview=interview, order=index, **question.model_dump())
                    for index, question in enumerate(generated, start=1)
                ])
                interview.status = InterviewStatus.READY
                interview.generation_status = GenerationStatus.COMPLETED
                interview.generation_error = ""
            interview.generation_started_at = None
            interview.generation_attempt = None
            interview.save(update_fields=["status", "generation_status", "generation_error", "generation_started_at", "generation_attempt"])
    except DatabaseError as exc:
        logger.warning("Question persistence failed: %s", type(exc).__name__)
        Interview.objects.filter(pk=interview_id, user=user, generation_attempt=attempt).update(
            status=InterviewStatus.DRAFT, generation_status=GenerationStatus.FAILED,
            generation_error="persistence_error", generation_started_at=None, generation_attempt=None,
        )
        interview = Interview.objects.get(pk=interview_id, user=user)
    return interview


def start_interview(interview_id, user):
    with transaction.atomic():
        interview = Interview.objects.select_for_update().get(pk=interview_id, user=user)
        if interview.status == InterviewStatus.IN_PROGRESS:
            return interview
        if interview.status != InterviewStatus.READY or interview.questions.count() != interview.total_questions:
            raise InterviewConflict("Interview must have all generated questions before it can start.")
        interview.status = InterviewStatus.IN_PROGRESS
        interview.started_at = timezone.now()
        interview.save(update_fields=["status", "started_at"])
        return interview


def complete_interview(interview_id, user):
    with transaction.atomic():
        interview = Interview.objects.select_for_update().get(pk=interview_id, user=user)
        report = InterviewReport.objects.filter(interview=interview).first()
        if report and interview.status == InterviewStatus.COMPLETED:
            return report
        if report or interview.status != InterviewStatus.IN_PROGRESS:
            raise InterviewConflict("Interview must be in progress and not already reported.")
        questions = list(interview.questions.select_related("answer__evaluation").order_by("order"))
        if len(questions) != interview.total_questions:
            raise InterviewConflict("All configured questions must be available.")
        score, maximum = Decimal(0), Decimal(0)
        feedback = {name: [] for name in ("strengths", "weaknesses", "recommendations")}
        missed = []
        for question in questions:
            try:
                answer = question.answer
                evaluation = answer.evaluation
            except ObjectDoesNotExist as exc:
                raise InterviewConflict("Every question must have an evaluated answer.") from exc
            awarded = evaluation.score
            if not awarded.is_finite() or awarded < 0 or awarded > question.max_score:
                raise InterviewConflict("An evaluation has an invalid score.")
            if question.question_type == InterviewMode.MCQ:
                valid_options = [option.get("id") for option in question.options if isinstance(option, dict)]
                if (answer.text not in valid_options or question.correct_answer not in valid_options
                        or awarded != (question.max_score if answer.text == question.correct_answer else 0)):
                    raise InterviewConflict("An MCQ evaluation does not match its answer key.")
                if not awarded:
                    missed.append(question)
                name = "strengths" if awarded else "weaknesses"
                if not getattr(evaluation, name):
                    feedback[name].append(f"Question {question.order}: {'correct' if awarded else 'incorrect'} answer.")
            elif question.question_type != InterviewMode.TEXT:
                raise InterviewConflict("Unsupported question type.")
            score += awarded
            maximum += question.max_score
            for name in feedback:
                values = getattr(evaluation, name)
                if not isinstance(values, list) or any(not isinstance(item, str) or not item.strip() for item in values):
                    raise InterviewConflict("An evaluation has invalid feedback.")
                for item in values:
                    if item not in feedback[name]:
                        feedback[name].append(item)
        if not maximum:
            raise InterviewConflict("The maximum score must be positive.")
        for question in missed:
            if not question.answer.evaluation.recommendations:
                concepts = [item for item in question.expected_concepts if isinstance(item, str) and item.strip()]
                topic = ", ".join(concepts[:3]) if concepts else f"the topic of question {question.order}"
                feedback["recommendations"].append(f"Review {topic} and practice a similar question.")
        if feedback["weaknesses"] and not feedback["recommendations"]:
            feedback["recommendations"].append("Practice the areas identified in your weaknesses and review the relevant concepts.")
        percentage = score * 100 / maximum
        level = "EXCELLENT" if percentage >= 80 else "GOOD" if percentage >= 60 else "NEEDS_IMPROVEMENT"
        report = InterviewReport.objects.create(
            interview=interview, overall_score=score, maximum_score=maximum, performance_level=level,
            category_scores={interview.category: {"score": float(score), "maximum_score": float(maximum),
                                                   "percentage": float(round(percentage, 2))}}, **feedback,
        )
        interview.status = InterviewStatus.COMPLETED
        interview.completed_at = timezone.now()
        interview.save(update_fields=["status", "completed_at"])
        return report
