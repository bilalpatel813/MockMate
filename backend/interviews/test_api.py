import uuid
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch

import httpx
from django.contrib.auth import get_user_model
from django.db import DatabaseError
from django.test import override_settings
from django.utils import timezone
from google.genai.errors import APIError
from drf_spectacular.generators import SchemaGenerator
from rest_framework.test import APITestCase

from ai.gemini_client import GeminiNotConfigured
from ai.response_parser import InvalidAIResponse
from interviews.models import GenerationStatus, Interview, InterviewStatus
from profiles.models import CandidateProfile
from questions.models import Question
from resumes.models import ProcessingStatus, Resume, ResumeAnalysis


BASE_URL = "/api/interviews/"
CONFIG = {
    "role": "Python Developer",
    "experience_level": "FRESHER",
    "interview_mode": "MCQ",
    "category": "TECHNICAL",
    "difficulty": "BEGINNER",
    "total_questions": 5,
}


def generated_questions(count=5, mode="MCQ"):
    questions = []
    for index in range(count):
        values = {
            "question_text": f"Question {index + 1}?",
            "question_type": mode,
            "options": [{"id": "A", "text": "First"}, {"id": "B", "text": "Second"}] if mode == "MCQ" else [],
            "correct_answer": "A" if mode == "MCQ" else "",
            "expected_concepts": ["private concept"],
            "evaluation_criteria": ["private criterion"],
            "max_score": 10,
        }
        questions.append(SimpleNamespace(model_dump=lambda values=values: values))
    return questions


@override_settings(GEMINI_TIMEOUT_SECONDS=5)
class InterviewAPITests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("candidate@example.com", "valid-password-123")
        self.other = get_user_model().objects.create_user("other@example.com", "valid-password-123")
        self.client.force_authenticate(self.user)
        self.generate_patch = patch("interviews.services.generate_questions", return_value=generated_questions())
        self.generate = self.generate_patch.start()
        self.addCleanup(self.generate_patch.stop)

    def create(self, **overrides):
        return self.client.post(BASE_URL, {**CONFIG, **overrides}, format="json")

    def new_interview(self, **overrides):
        response = self.create(**overrides)
        self.assertEqual(response.status_code, 201, response.data)
        return response.data["data"]["id"]

    def url(self, interview_id, action=""):
        return f"{BASE_URL}{interview_id}/{action}"

    def test_creation_persists_configuration_and_initial_state_without_resume(self):
        response = self.create()
        self.assertEqual(response.status_code, 201)
        data = response.data["data"]
        for field, value in CONFIG.items():
            self.assertEqual(data[field], value)
        self.assertIsNone(data["resume"])
        self.assertEqual(data["custom_role"], "")
        self.assertEqual(data["status"], "DRAFT")
        self.assertEqual(data["generation_status"], "NOT_STARTED")
        self.assertEqual(data["generation_error"], "")
        self.assertEqual(data["question_count"], 0)
        self.assertIsNone(data["started_at"])
        self.assertIsNone(data["completed_at"])
        self.assertEqual(Interview.objects.get(pk=data["id"]).user, self.user)
        self.generate.assert_not_called()

    def test_supported_configuration_values_and_question_counts(self):
        choices = {
            "role": ["Python Developer", "Java Developer", "Frontend Developer", "Backend Developer", "Full Stack Developer", "Data Analyst", "Machine Learning Engineer"],
            "experience_level": ["FRESHER", "STUDENT", "0-1", "1-3", "3+"],
            "interview_mode": ["MCQ", "TEXT"],
            "category": ["TECHNICAL", "HR", "MIXED"],
            "difficulty": ["BEGINNER", "INTERMEDIATE", "ADVANCED"],
            "total_questions": [5, 10, 15],
        }
        for field, values in choices.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    response = self.create(**{field: value})
                    self.assertEqual(response.status_code, 201, response.data)
                    self.assertEqual(response.data["data"][field], value)

    def test_invalid_or_missing_configuration_is_rejected(self):
        invalid = {
            "role": "Architect", "experience_level": "EXPERT", "interview_mode": "VOICE",
            "category": "OTHER", "difficulty": "EASY", "total_questions": 6,
        }
        for field, value in invalid.items():
            with self.subTest(field=field, value=value):
                response = self.create(**{field: value})
                self.assertEqual(response.status_code, 400, response.data)
        for field in CONFIG:
            with self.subTest(missing=field):
                payload = {key: value for key, value in CONFIG.items() if key != field}
                self.assertEqual(self.client.post(BASE_URL, payload, format="json").status_code, 400)
        self.assertEqual(Interview.objects.count(), 0)

    def test_client_cannot_set_owner_or_interview_state_on_creation(self):
        response = self.create(user=self.other.pk, status="IN_PROGRESS", generation_status="COMPLETED",
                               generation_error="spoofed", question_count=99, started_at="2026-01-01T00:00:00Z")
        self.assertEqual(response.status_code, 201)
        data = response.data["data"]
        interview = Interview.objects.get(pk=data["id"])
        self.assertEqual(interview.user, self.user)
        self.assertEqual(data["status"], "DRAFT")
        self.assertEqual(data["generation_status"], "NOT_STARTED")
        self.assertEqual(data["generation_error"], "")
        self.assertEqual(data["question_count"], 0)
        self.assertIsNone(data["started_at"])

    def test_custom_role_is_required_trimmed_and_exclusive(self):
        for value in (None, "", "   "):
            with self.subTest(value=value):
                payload = {"role": "Custom"}
                if value is not None:
                    payload["custom_role"] = value
                self.assertEqual(self.create(**payload).status_code, 400)
        self.assertEqual(self.create(custom_role="Designer").status_code, 400)
        self.assertEqual(self.create(role="Custom", custom_role="x" * 121).status_code, 400)
        response = self.create(role="Custom", custom_role="  Security Engineer  ")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["data"]["custom_role"], "Security Engineer")
        interview_id = response.data["data"]["id"]
        self.client.post(self.url(interview_id, "generate/"))
        self.assertEqual(self.generate.call_args.args[0]["configuration"]["role"], "Security Engineer")

    def test_resume_must_belong_to_candidate_and_missing_resume_is_valid(self):
        own = Resume.objects.create(user=self.user, file="own.pdf", extracted_text="own")
        foreign = Resume.objects.create(user=self.other, file="other.pdf", extracted_text="private")
        own_response = self.create(resume=str(own.pk))
        self.assertEqual(own_response.status_code, 201)
        self.assertEqual(str(own_response.data["data"]["resume"]), str(own.pk))
        for resume_id in (str(foreign.pk), str(uuid.uuid4()), "not-a-uuid"):
            with self.subTest(resume_id=resume_id):
                self.assertEqual(self.create(resume=resume_id).status_code, 400)
        self.assertEqual(self.create(resume=None).status_code, 201)
        self.assertEqual(Interview.objects.count(), 2)

    def test_generation_uses_only_own_completed_resume_and_fresher_profile(self):
        CandidateProfile.objects.update_or_create(user=self.user, defaults={"skills": ["Python"], "projects": []})
        resume = Resume.objects.create(user=self.user, file="own.pdf", extracted_text="raw secret")
        analysis = ResumeAnalysis.objects.create(resume=resume, analysis_status=ProcessingStatus.COMPLETED,
                                                 summary="Python summary", skills=["Python"])
        interview_id = self.new_interview(resume=str(resume.pk))
        self.assertEqual(self.client.post(self.url(interview_id, "generate/")).status_code, 200)
        context, count, mode = self.generate.call_args.args
        self.assertEqual(context["candidate_profile"]["skills"], ["Python"])
        self.assertEqual(context["resume_analysis"]["summary"], "Python summary")
        self.assertNotIn("raw secret", str(context))
        self.assertEqual((count, mode), (5, "MCQ"))
        analysis.analysis_status = ProcessingStatus.FAILED
        analysis.save(update_fields=["analysis_status"])
        second = self.new_interview(resume=str(resume.pk))
        self.client.post(self.url(second, "generate/"))
        self.assertIsNone(self.generate.call_args.args[0]["resume_analysis"])
        third = self.new_interview()
        self.client.post(self.url(third, "generate/"))
        self.assertIsNone(self.generate.call_args.args[0]["resume_analysis"])

    def test_authentication_and_ownership_for_all_endpoints(self):
        interview_id = self.new_interview()
        endpoints = [("get", ""), ("get", "preview/"), ("post", "generate/"),
                     ("post", "start/"), ("get", "questions/")]
        self.client.force_authenticate(self.other)
        for method, action in endpoints:
            with self.subTest(user="other", action=action):
                self.assertEqual(getattr(self.client, method)(self.url(interview_id, action)).status_code, 404)
        self.generate.assert_not_called()
        self.assertEqual(Interview.objects.get(pk=interview_id).status, InterviewStatus.DRAFT)
        self.client.force_authenticate(user=None)
        self.assertEqual(self.create().status_code, 401)
        for method, action in endpoints:
            with self.subTest(user="anonymous", action=action):
                self.assertEqual(getattr(self.client, method)(self.url(interview_id, action)).status_code, 401)

    def test_other_candidate_cannot_access_started_interview_or_question(self):
        interview_id = self.new_interview()
        self.client.post(self.url(interview_id, "generate/"))
        self.client.post(self.url(interview_id, "start/"))
        self.client.force_authenticate(self.other)
        for method, action in [("get", ""), ("get", "preview/"), ("get", "questions/"),
                               ("post", "start/"), ("post", "generate/")]:
            with self.subTest(action=action):
                self.assertEqual(getattr(self.client, method)(self.url(interview_id, action)).status_code, 404)
        self.assertEqual(Interview.objects.get(pk=interview_id).status, InterviewStatus.IN_PROGRESS)

    def test_preview_start_and_candidate_question_do_not_expose_answers(self):
        for mode in ("MCQ", "TEXT"):
            with self.subTest(mode=mode):
                self.generate.return_value = generated_questions(mode=mode)
                interview_id = self.new_interview(interview_mode=mode)
                self.assertEqual(self.client.post(self.url(interview_id, "start/")).status_code, 409)
                self.assertEqual(self.client.get(self.url(interview_id, "questions/")).status_code, 409)
                ready = self.client.post(self.url(interview_id, "generate/"))
                self.assertEqual(ready.status_code, 200)
                self.assertEqual(ready.data["data"]["status"], "READY")
                self.assertEqual(ready.data["data"]["question_count"], 5)
                self.assertEqual(self.client.get(self.url(interview_id, "questions/")).status_code, 409)
                preview = self.client.get(self.url(interview_id, "preview/"))
                detail = self.client.get(self.url(interview_id))
                self.assertEqual(preview.status_code, 200)
                self.assertEqual(preview.data, detail.data)
                started = self.client.post(self.url(interview_id, "start/"))
                self.assertEqual(started.status_code, 200)
                self.assertEqual(started.data["data"]["status"], "IN_PROGRESS")
                self.assertIsNotNone(started.data["data"]["started_at"])
                question = self.client.get(self.url(interview_id, "questions/"))
                self.assertEqual(question.status_code, 200)
                item = question.data["data"]["question"]
                self.assertEqual(item["order"], 1)
                self.assertEqual(item["question_type"], mode)
                self.assertEqual(set(item), {"id", "question_text", "question_type", "options", "max_score", "order"})
                self.assertEqual(len(item["options"]), 2 if mode == "MCQ" else 0)
                for response in (ready, preview, detail, started, question):
                    for secret in ("correct_answer", "expected_concepts", "evaluation_criteria", "private concept", "private criterion"):
                        self.assertNotIn(secret, str(response.data))
                self.assertEqual(self.client.post(self.url(interview_id, "generate/")).status_code, 409)
                repeated = self.client.post(self.url(interview_id, "start/"))
                self.assertEqual(repeated.data["data"]["started_at"], started.data["data"]["started_at"])

    def test_option_serializer_does_not_expose_extra_nested_fields(self):
        interview_id = self.new_interview()
        self.client.post(self.url(interview_id, "generate/"))
        first = Question.objects.get(interview_id=interview_id, order=1)
        first.options = [{"id": "A", "text": "First", "correct_answer": True, "is_correct": True},
                         {"id": "B", "text": "Second", "is_correct": False}]
        first.save(update_fields=["options"])
        self.client.post(self.url(interview_id, "start/"))
        options = self.client.get(self.url(interview_id, "questions/")).data["data"]["question"]["options"]
        self.assertEqual(options, [{"id": "A", "text": "First"}, {"id": "B", "text": "Second"}])

    def test_start_requires_ready_status_and_complete_question_set(self):
        interview_id = self.new_interview()
        self.client.post(self.url(interview_id, "generate/"))
        Question.objects.filter(interview_id=interview_id, order=5).delete()
        self.assertEqual(self.client.post(self.url(interview_id, "start/")).status_code, 409)
        interview = Interview.objects.get(pk=interview_id)
        self.assertEqual(interview.status, InterviewStatus.READY)
        self.assertIsNone(interview.started_at)

    def test_generation_errors_are_safe_and_retryable(self):
        errors = [
            (GeminiNotConfigured(), "not_configured"),
            (InvalidAIResponse("private schema detail"), "invalid_response"),
            (httpx.ReadTimeout("private timeout"), "timeout"),
            (APIError(429, {"message": "private quota"}), "quota_exceeded"),
            (APIError(504, {"message": "private timeout"}), "timeout"),
            (APIError(500, {"message": "private provider"}), "provider_error"),
            (RuntimeError("private unexpected error"), "provider_error"),
        ]
        for exception, code in errors:
            with self.subTest(code=code, exception=type(exception).__name__):
                interview_id = self.new_interview()
                self.generate.side_effect = exception
                response = self.client.post(self.url(interview_id, "generate/"))
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data["data"]["status"], "DRAFT")
                self.assertEqual(response.data["data"]["generation_status"], "FAILED")
                self.assertEqual(response.data["data"]["generation_error"], code)
                self.assertNotIn("private", str(response.data))
                self.assertFalse(Question.objects.filter(interview_id=interview_id).exists())
                self.assertEqual(self.client.post(self.url(interview_id, "start/")).status_code, 409)
                self.generate.side_effect = None
                retry = self.client.post(self.url(interview_id, "generate/"))
                self.assertEqual(retry.data["data"]["status"], "READY")
                self.assertEqual(retry.data["data"]["generation_status"], "COMPLETED")
                self.assertEqual(retry.data["data"]["generation_error"], "")
                self.assertEqual(retry.data["data"]["question_count"], 5)

    def test_persistence_failure_is_atomic_and_retryable(self):
        interview_id = self.new_interview()
        bulk_create = Question.objects.bulk_create

        def partial_write_then_fail(questions):
            bulk_create(questions[:1])
            raise DatabaseError("private db detail")

        with patch("interviews.services.Question.objects.bulk_create", side_effect=partial_write_then_fail):
            response = self.client.post(self.url(interview_id, "generate/"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["generation_error"], "persistence_error")
        self.assertEqual(response.data["data"]["generation_status"], "FAILED")
        self.assertNotIn("private", str(response.data))
        self.assertFalse(Question.objects.filter(interview_id=interview_id).exists())
        self.assertEqual(self.client.post(self.url(interview_id, "generate/")).data["data"]["question_count"], 5)

    def test_repeated_generation_is_idempotent_and_does_not_duplicate_questions(self):
        interview_id = self.new_interview()
        first = self.client.post(self.url(interview_id, "generate/"))
        ids = list(Question.objects.filter(interview_id=interview_id).values_list("id", flat=True))
        second = self.client.post(self.url(interview_id, "generate/"))
        self.assertEqual(first.data, second.data)
        self.assertEqual(list(Question.objects.filter(interview_id=interview_id).values_list("id", flat=True)), ids)
        self.generate.assert_called_once()

    def test_inflight_attempt_is_not_duplicated_but_stale_attempt_is_retried(self):
        interview_id = self.new_interview()
        Interview.objects.filter(pk=interview_id).update(status=InterviewStatus.GENERATING,
            generation_status=GenerationStatus.PROCESSING, generation_started_at=timezone.now(), generation_attempt=uuid.uuid4())
        response = self.client.post(self.url(interview_id, "generate/"))
        self.assertEqual(response.data["data"]["status"], "GENERATING")
        self.generate.assert_not_called()
        Interview.objects.filter(pk=interview_id).update(generation_started_at=timezone.now() - timedelta(minutes=3))
        response = self.client.post(self.url(interview_id, "generate/"))
        self.assertEqual(response.data["data"]["status"], "READY")
        self.generate.assert_called_once()

    def test_superseded_attempt_cannot_publish_questions(self):
        interview_id = self.new_interview()
        new_attempt = uuid.uuid4()

        def supersede(*args):
            Interview.objects.filter(pk=interview_id).update(generation_attempt=new_attempt)
            return generated_questions()

        self.generate.side_effect = supersede
        response = self.client.post(self.url(interview_id, "generate/"))
        self.assertEqual(response.data["data"]["status"], "GENERATING")
        self.assertEqual(Interview.objects.get(pk=interview_id).generation_attempt, new_attempt)
        self.assertFalse(Question.objects.filter(interview_id=interview_id).exists())

    def test_schema_documents_interview_endpoints_and_safe_question_fields(self):
        schema = SchemaGenerator().get_schema(request=None, public=True)
        paths = schema["paths"]
        root = "/api/interviews/"
        self.assertEqual(set(paths[root]["post"]["responses"]), {"201", "400", "401"})
        for action, method in (("", "get"), ("preview/", "get"), ("generate/", "post"),
                               ("start/", "post"), ("questions/", "get")):
            responses = paths[f"{root}{{interview_id}}/{action}"][method]["responses"]
            self.assertTrue({"200", "401", "404"}.issubset(responses))
            if action in ("generate/", "start/", "questions/"):
                self.assertIn("409", responses)
        fields = schema["components"]["schemas"]["CandidateQuestion"]["properties"]
        self.assertEqual(set(fields), {"id", "question_text", "question_type", "options", "max_score", "order"})
