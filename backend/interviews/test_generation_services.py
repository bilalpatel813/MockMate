import json
import uuid
from datetime import timedelta
from unittest.mock import patch

import httpx
from django.contrib.auth import get_user_model
from django.db import DatabaseError
from django.test import TestCase, override_settings
from django.utils import timezone
from google.genai.errors import APIError

from ai.gemini_client import GeminiNotConfigured
from ai.question_generator import GeneratedQuestion
from ai.response_parser import InvalidAIResponse
from interviews.models import GenerationStatus, Interview, InterviewStatus
from interviews.services import InterviewConflict, candidate_context, generate_interview, start_interview
from profiles.models import CandidateProfile
from questions.models import Question
from resumes.models import ProcessingStatus, Resume, ResumeAnalysis

from .test_question_generation import question


@override_settings(GEMINI_TIMEOUT_SECONDS=5)
class InterviewGenerationServiceTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("candidate@example.com", "password-123")
        self.other = get_user_model().objects.create_user("other@example.com", "password-123")
        self.interview = Interview.objects.create(
            user=self.user, role="Python Developer", experience_level="FRESHER", interview_mode="MCQ",
            category="TECHNICAL", difficulty="BEGINNER", total_questions=5,
        )

    def generated(self, mode="MCQ"):
        return [GeneratedQuestion.model_validate(question(mode, f"Question {i}")) for i in range(5)]

    def assert_failed(self, error):
        self.interview.refresh_from_db()
        self.assertEqual(self.interview.status, InterviewStatus.DRAFT)
        self.assertEqual(self.interview.generation_status, GenerationStatus.FAILED)
        self.assertEqual(self.interview.generation_error, error)
        self.assertIsNone(self.interview.generation_attempt)
        self.assertIsNone(self.interview.generation_started_at)
        self.assertFalse(self.interview.questions.exists())

    def test_success_persists_ordered_questions_and_is_idempotent(self):
        for mode in ("MCQ", "TEXT"):
            with self.subTest(mode=mode):
                self.interview.interview_mode = mode
                self.interview.save(update_fields=["interview_mode"])
                items = self.generated(mode)
                with patch("interviews.services.generate_questions", return_value=items) as generate:
                    result = generate_interview(self.interview.pk, self.user)
                    again = generate_interview(self.interview.pk, self.user)
                generate.assert_called_once_with(candidate_context(self.interview), 5, mode)
                self.assertEqual(result.status, InterviewStatus.READY)
                self.assertEqual(again.generation_status, GenerationStatus.COMPLETED)
                self.assertEqual(again.generation_error, "")
                self.assertIsNone(again.generation_attempt)
                self.assertIsNone(again.generation_started_at)
                rows = list(self.interview.questions.order_by("order").values(
                    "question_text", "question_type", "options", "correct_answer", "expected_concepts", "evaluation_criteria", "max_score", "order"))
                self.assertEqual(rows, [{**item.model_dump(), "order": i} for i, item in enumerate(items, 1)])
                self.interview.questions.all().delete()
                self.interview.status = InterviewStatus.DRAFT
                self.interview.save(update_fields=["status"])

    def test_provider_failures_are_sanitized_and_retryable(self):
        failures = [
            (GeminiNotConfigured("secret"), "not_configured"),
            (InvalidAIResponse("secret"), "invalid_response"),
            (TimeoutError("secret"), "timeout"),
            (httpx.ReadTimeout("secret"), "timeout"),
            (APIError(429, {"message": "secret"}), "quota_exceeded"),
            (APIError(408, {"message": "secret"}), "timeout"),
            (APIError(504, {"message": "secret"}), "timeout"),
            (APIError(500, {"message": "secret"}), "provider_error"),
            (RuntimeError("secret"), "provider_error"),
        ]
        for exception, code in failures:
            with self.subTest(code=code, exception=type(exception).__name__):
                with patch("interviews.services.generate_questions", side_effect=exception):
                    generate_interview(self.interview.pk, self.user)
                self.assert_failed(code)
                with patch("interviews.services.generate_questions", return_value=self.generated()) as generate:
                    result = generate_interview(self.interview.pk, self.user)
                generate.assert_called_once()
                self.assertEqual(result.status, InterviewStatus.READY)
                self.assertEqual(result.generation_error, "")
                self.assertEqual(self.interview.questions.count(), 5)
                self.interview.questions.all().delete()
                self.interview.status = InterviewStatus.DRAFT
                self.interview.save(update_fields=["status"])

    def test_active_and_stale_attempts_and_old_result_fencing(self):
        attempt = uuid.uuid4()
        Interview.objects.filter(pk=self.interview.pk).update(
            status=InterviewStatus.GENERATING, generation_status=GenerationStatus.PROCESSING,
            generation_started_at=timezone.now(), generation_attempt=attempt,
        )
        with patch("interviews.services.generate_questions") as generate:
            result = generate_interview(self.interview.pk, self.user)
        generate.assert_not_called()
        self.assertEqual(result.generation_attempt, attempt)
        Interview.objects.filter(pk=self.interview.pk).update(generation_started_at=timezone.now() - timedelta(minutes=3))
        newer_attempt = uuid.uuid4()

        def replace_attempt(*args):
            current = Interview.objects.get(pk=self.interview.pk)
            self.assertNotEqual(current.generation_attempt, attempt)
            Interview.objects.filter(pk=self.interview.pk).update(generation_attempt=newer_attempt)
            return self.generated()

        with patch("interviews.services.generate_questions", side_effect=replace_attempt) as generate:
            result = generate_interview(self.interview.pk, self.user)
        generate.assert_called_once()
        self.assertEqual(result.generation_attempt, newer_attempt)
        self.assertEqual(result.status, InterviewStatus.GENERATING)
        self.assertFalse(self.interview.questions.exists())

    def test_stale_attempt_is_retried_successfully(self):
        Interview.objects.filter(pk=self.interview.pk).update(
            status=InterviewStatus.GENERATING, generation_status=GenerationStatus.PROCESSING,
            generation_started_at=timezone.now() - timedelta(minutes=3), generation_attempt=uuid.uuid4(),
        )
        with patch("interviews.services.generate_questions", return_value=self.generated()) as generate:
            result = generate_interview(self.interview.pk, self.user)
        generate.assert_called_once()
        self.assertEqual(result.status, InterviewStatus.READY)
        self.assertEqual(self.interview.questions.count(), 5)

    def test_invalid_provider_response_fails_without_partial_questions_then_retries(self):
        invalid = [question(text="Duplicate") for _ in range(5)]
        valid = [question(text=f"Question {i}") for i in range(5)]
        responses = [json.dumps({"questions": invalid}), json.dumps({"questions": valid})]
        with patch("ai.question_generator.generate_structured_json", side_effect=responses) as provider:
            generate_interview(self.interview.pk, self.user)
            self.assert_failed("invalid_response")
            result = generate_interview(self.interview.pk, self.user)
        self.assertEqual(provider.call_count, 2)
        self.assertEqual(result.status, InterviewStatus.READY)
        self.assertEqual(self.interview.questions.count(), 5)

    def test_partial_persistence_rolls_back_and_retry_succeeds(self):
        def partial_then_fail(questions):
            questions[0].save(force_insert=True)
            raise DatabaseError("private database detail")

        with patch("interviews.services.generate_questions", return_value=self.generated()), \
             patch("interviews.services.Question.objects.bulk_create", side_effect=partial_then_fail):
            generate_interview(self.interview.pk, self.user)
        self.assert_failed("persistence_error")
        with patch("interviews.services.generate_questions", return_value=self.generated()):
            result = generate_interview(self.interview.pk, self.user)
        self.assertEqual(result.status, InterviewStatus.READY)
        self.assertEqual(self.interview.questions.count(), 5)

    def test_existing_questions_and_started_interviews_cannot_generate(self):
        Question.objects.create(interview=self.interview, order=1, **self.generated()[0].model_dump())
        with patch("interviews.services.generate_questions") as generate:
            with self.assertRaises(InterviewConflict):
                generate_interview(self.interview.pk, self.user)
            self.interview.questions.all().delete()
            for status in (InterviewStatus.IN_PROGRESS, InterviewStatus.COMPLETED):
                Interview.objects.filter(pk=self.interview.pk).update(status=status)
                with self.subTest(status=status), self.assertRaises(InterviewConflict):
                    generate_interview(self.interview.pk, self.user)
        generate.assert_not_called()

    def test_start_requires_complete_ready_interview_and_is_idempotent(self):
        with self.assertRaises(InterviewConflict):
            start_interview(self.interview.pk, self.user)
        Interview.objects.filter(pk=self.interview.pk).update(status=InterviewStatus.READY)
        with self.assertRaises(InterviewConflict):
            start_interview(self.interview.pk, self.user)
        Question.objects.bulk_create([
            Question(interview=self.interview, order=i, **item.model_dump())
            for i, item in enumerate(self.generated(), 1)
        ])
        started = start_interview(self.interview.pk, self.user)
        self.assertEqual(started.status, InterviewStatus.IN_PROGRESS)
        self.assertIsNotNone(started.started_at)
        self.assertEqual(start_interview(self.interview.pk, self.user).started_at, started.started_at)

    def test_user_cannot_generate_or_start_another_users_interview(self):
        with patch("interviews.services.generate_questions") as generate:
            with self.assertRaises(Interview.DoesNotExist):
                generate_interview(self.interview.pk, self.other)
            with self.assertRaises(Interview.DoesNotExist):
                start_interview(self.interview.pk, self.other)
        generate.assert_not_called()
        self.interview.refresh_from_db()
        self.assertEqual(self.interview.status, InterviewStatus.DRAFT)

    def test_context_only_includes_owned_completed_analysis_and_bounded_profile(self):
        CandidateProfile.objects.create(user=self.user, bio="b" * 2001, skills=[str(i) for i in range(35)],
                                        projects=[{"name": str(i)} for i in range(12)])
        resume = Resume.objects.create(user=self.user, file="resume.pdf", extracted_text="text")
        analysis = ResumeAnalysis.objects.create(resume=resume, analysis_status=ProcessingStatus.COMPLETED,
                                                 summary="s" * 2001, skills=["x" * 1001] * 21)
        self.interview.resume = resume
        self.interview.custom_role = "Custom role"
        context = candidate_context(self.interview)
        self.assertEqual(context["configuration"]["role"], "Custom role")
        self.assertEqual(len(context["candidate_profile"]["bio"]), 2000)
        self.assertEqual(len(context["candidate_profile"]["skills"]), 30)
        self.assertEqual(len(context["candidate_profile"]["projects"]), 10)
        self.assertEqual(len(context["resume_analysis"]["summary"]), 2000)
        self.assertEqual(len(context["resume_analysis"]["skills"]), 20)
        self.assertEqual(len(context["resume_analysis"]["skills"][0]), 1000)
        analysis.analysis_status = ProcessingStatus.FAILED
        analysis.save(update_fields=["analysis_status"])
        self.assertIsNone(candidate_context(self.interview)["resume_analysis"])
        analysis.analysis_status = ProcessingStatus.COMPLETED
        analysis.save(update_fields=["analysis_status"])
        resume.user = self.other
        resume.save(update_fields=["user"])
        self.assertIsNone(candidate_context(self.interview)["resume_analysis"])
