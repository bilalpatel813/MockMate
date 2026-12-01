import json
import uuid
from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import DatabaseError
from django.test import override_settings
from django.utils import timezone
from drf_spectacular.generators import SchemaGenerator
from rest_framework.test import APITestCase

from answers.models import Answer, Evaluation, EvaluationAttempt
from interviews.models import Interview, InterviewStatus
from questions.models import Question


@override_settings(GEMINI_TIMEOUT_SECONDS=5)
class AnswerAPITests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("candidate@example.com", "password")
        self.other = get_user_model().objects.create_user("other@example.com", "password")
        self.client.force_authenticate(self.user)
        self.interview = Interview.objects.create(
            user=self.user, role="Python Developer", experience_level="FRESHER", interview_mode="MCQ",
            category="TECHNICAL", difficulty="BEGINNER", total_questions=5, status=InterviewStatus.IN_PROGRESS,
        )
        self.questions = [Question.objects.create(
            interview=self.interview, order=i, question_text=f"Question {i}", question_type="MCQ",
            options=[{"id": "A", "text": "One"}, {"id": "B", "text": "Two"}], correct_answer="A", max_score=10,
        ) for i in range(1, 6)]
        self.url = f"/api/interviews/{self.interview.pk}/answers/"
        self.question_url = f"/api/interviews/{self.interview.pk}/questions/"

    def submit(self, question=None, answer="A", **extra):
        return self.client.post(self.url, {"question_id": str((question or self.questions[0]).pk),
                                           "answer": answer, **extra}, format="json")

    def make_text(self):
        self.interview.interview_mode = "TEXT"
        self.interview.save(update_fields=["interview_mode"])
        question = self.questions[0]
        question.question_type = "TEXT"
        question.options = []
        question.correct_answer = ""
        question.expected_concepts = ["Python"]
        question.evaluation_criteria = ["Accuracy"]
        question.save()
        return question

    def test_mcq_scores_order_retry_and_current_question(self):
        with patch("answers.services.generate_structured_json") as ai:
            self.assertEqual(self.submit(self.questions[1]).status_code, 409)
            self.assertEqual(self.submit(answer="C").status_code, 400)
            self.assertEqual(self.submit(answer="A", score=10).status_code, 400)
            response = self.submit(answer="A")
            self.assertEqual(response.status_code, 201, response.data)
            self.assertEqual(response.data["data"]["evaluation"]["score"], "10.00")
            self.assertEqual(self.questions[0].answer.evaluation.score, Decimal("10.00"))
            self.assertEqual(self.submit(answer="A").status_code, 200)
            self.assertEqual(self.submit(answer="B").status_code, 409)
            self.assertEqual(self.client.get(self.question_url).data["data"]["question"]["order"], 2)
            self.assertEqual(self.submit(self.questions[1], "B").data["data"]["evaluation"]["score"], "0.00")
            for question in self.questions[2:]:
                self.assertEqual(self.submit(question).status_code, 201)
            self.assertIsNone(self.client.get(self.question_url).data["data"]["question"])
            self.assertEqual(Answer.objects.count(), 5)
            self.assertEqual(Evaluation.objects.count(), 5)
            ai.assert_not_called()

    def test_auth_ownership_state_and_invalid_input(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.submit().status_code, 401)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.submit().status_code, 404)
        self.client.force_authenticate(self.user)
        for state in (InterviewStatus.DRAFT, InterviewStatus.READY, InterviewStatus.COMPLETED):
            Interview.objects.filter(pk=self.interview.pk).update(status=state)
            self.assertEqual(self.submit().status_code, 409)
        Interview.objects.filter(pk=self.interview.pk).update(status=InterviewStatus.IN_PROGRESS)
        self.assertEqual(self.client.post(self.url, {"question_id": str(uuid.uuid4()), "answer": "A"}, format="json").status_code, 400)
        for value in ("", "  ", None, 1, "a\x00b", "x" * 20001):
            self.assertEqual(self.submit(answer=value).status_code, 400, repr(value))
        self.assertFalse(Answer.objects.exists())

    def test_text_evaluation_persisted_and_no_repeat_gemini(self):
        self.make_text()
        raw = json.dumps({"score": 7.25, "strengths": ["Clear"], "weaknesses": [], "recommendations": ["Expand"]})
        with patch("answers.services.generate_structured_json", return_value=raw) as ai:
            result = self.submit(answer="My answer")
            self.assertEqual(result.status_code, 201, result.data)
            self.assertEqual(result.data["data"]["evaluation"]["score"], "7.25")
            self.assertEqual(Answer.objects.get().evaluation.recommendations, ["Expand"])
            self.assertEqual(self.submit(answer="My answer").status_code, 200)
            self.assertEqual(self.submit(answer="different").status_code, 409)
            ai.assert_called_once()
        self.assertFalse(EvaluationAttempt.objects.exists())

    def test_invalid_ai_responses_and_failures_do_not_persist(self):
        self.make_text()
        base = {"score": 5, "strengths": [], "weaknesses": [], "recommendations": []}
        bad_values = [
            {**base, "score": -1}, {**base, "score": 10.01}, {**base, "score": 1.234},
            {**base, "score": "5"}, {**base, "score": True}, {**base, "score": None},
            {**base, "strengths": "good"}, {**base, "weaknesses": [1]},
            {**base, "recommendations": ["\u0000"]}, {**base, "extra": "no"},
            {key: value for key, value in base.items() if key != "score"},
        ]
        malformed = [json.dumps(item) for item in bad_values] + [
            "not JSON", '{"score":1,"score":2,"strengths":[],"weaknesses":[],"recommendations":[]}',
            '{"score":10.0000000000000001,"strengths":[],"weaknesses":[],"recommendations":[]}',
            '{"score":NaN,"strengths":[],"weaknesses":[],"recommendations":[]}',
        ]
        for raw in malformed:
            with self.subTest(raw=raw), patch("answers.services.generate_structured_json", return_value=raw):
                response = self.submit(answer="text")
                self.assertEqual(response.status_code, 503, response.data)
                self.assertFalse(Answer.objects.exists())
                self.assertFalse(EvaluationAttempt.objects.exists())
        with patch("answers.services.generate_structured_json", side_effect=RuntimeError("private provider secret")):
            response = self.submit(answer="text")
            self.assertEqual(response.status_code, 503)
            self.assertNotIn("private", str(response.data))

    def test_inflight_attempt_is_not_duplicated_and_stale_attempt_can_be_retried(self):
        question = self.make_text()
        raw = json.dumps({"score": 5, "strengths": [], "weaknesses": [], "recommendations": []})

        def in_flight(*args):
            self.assertEqual(self.submit(answer="text").status_code, 409)
            return raw

        with patch("answers.services.generate_structured_json", side_effect=in_flight) as ai:
            self.assertEqual(self.submit(answer="text").status_code, 201)
            ai.assert_called_once()
        Answer.objects.all().delete()
        EvaluationAttempt.objects.create(question=question, started_at=timezone.now() - timedelta(minutes=3))
        with patch("answers.services.generate_structured_json", return_value=raw):
            self.assertEqual(self.submit(answer="text").status_code, 201)

    def test_report_completion_and_superseded_evaluation_cannot_persist(self):
        question = self.make_text()
        raw = json.dumps({"score": 5, "strengths": [], "weaknesses": [], "recommendations": []})

        def complete(*args):
            Interview.objects.filter(pk=self.interview.pk).update(status=InterviewStatus.COMPLETED)
            return raw

        with patch("answers.services.generate_structured_json", side_effect=complete):
            self.assertEqual(self.submit(answer="text").status_code, 409)
        self.assertFalse(Answer.objects.exists())
        self.assertFalse(EvaluationAttempt.objects.exists())
        Interview.objects.filter(pk=self.interview.pk).update(status=InterviewStatus.IN_PROGRESS)

        def supersede(*args):
            EvaluationAttempt.objects.filter(question=question).update(token=uuid.uuid4())
            return raw

        with patch("answers.services.generate_structured_json", side_effect=supersede):
            self.assertEqual(self.submit(answer="text").status_code, 409)
        self.assertFalse(Answer.objects.exists())
        self.assertTrue(EvaluationAttempt.objects.exists())

    def test_atomic_persistence_on_evaluation_write_failure(self):
        with patch("answers.services.Evaluation.objects.create", side_effect=DatabaseError("failure")):
            with self.assertRaises(DatabaseError):
                self.submit()
        self.assertFalse(Answer.objects.exists())

    def test_schema_includes_answer_endpoint(self):
        schema = SchemaGenerator().get_schema(request=None, public=True)
        responses = schema["paths"]["/api/interviews/{interview_id}/answers/"]["post"]["responses"]
        self.assertTrue({"200", "201", "400", "401", "404", "409", "503"}.issubset(responses))
