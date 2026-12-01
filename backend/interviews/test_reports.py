import uuid
from decimal import Decimal
from unittest.mock import patch

from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import DatabaseError
from rest_framework.test import APITestCase

from answers.models import Answer, Evaluation
from interviews.models import Interview, InterviewStatus
from questions.models import Question


class InterviewReportAPITests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("reports@example.com", "password")
        self.other = get_user_model().objects.create_user("other-reports@example.com", "password")
        self.client.force_authenticate(self.user)
        # Fail closed even if the implementation imports a Gemini helper under another name.
        for target in ("ai.gemini_client.genai.Client", "httpx.Client.request", "httpx.AsyncClient.request",
                       "requests.sessions.Session.request"):
            patcher = patch(target, side_effect=AssertionError("Unexpected external call"))
            mocked = patcher.start()
            self.addCleanup(patcher.stop)
            self.addCleanup(mocked.assert_not_called)
        self.gemini_patch = patch("answers.services.generate_structured_json", side_effect=AssertionError("Unexpected Gemini call"))
        self.gemini = self.gemini_patch.start()
        self.addCleanup(self.gemini_patch.stop)
        self.addCleanup(self.gemini.assert_not_called)

    def interview(self, mode="TEXT", category="TECHNICAL", status=InterviewStatus.IN_PROGRESS):
        return Interview.objects.create(
            user=self.user, role="Python Developer", experience_level="FRESHER",
            interview_mode=mode, category=category, difficulty="BEGINNER",
            total_questions=5, status=status,
        )

    def populate(self, interview, maxima=(5, 10, 15, 8, 12), scores=(5, 5, 10, 4, 6)):
        questions = []
        for order, (maximum, score) in enumerate(zip(maxima, scores), 1):
            mcq = interview.interview_mode == "MCQ"
            question = Question.objects.create(
                interview=interview, order=order, question_text=f"Question {order}",
                question_type=interview.interview_mode, max_score=maximum,
                options=[{"id": "A", "text": "Correct"}, {"id": "B", "text": "Wrong"}] if mcq else [],
                correct_answer="A" if mcq else "",
            )
            answer = Answer.objects.create(question=question, text="A" if mcq and score == maximum else "B" if mcq else f"Answer {order}")
            Evaluation.objects.create(
                answer=answer, score=score, strengths=[f"strength {order}"],
                weaknesses=[f"weakness {order}"], recommendations=[f"recommendation {order}"],
            )
            questions.append(question)
        return questions

    def url(self, interview, action):
        return f"/api/interviews/{interview.pk}/{action}/"

    def report_model(self):
        try:
            return apps.get_model("interviews", "InterviewReport")
        except LookupError:
            self.fail("InterviewReport model has not been implemented")

    def report_data(self, response):
        self.assertEqual(response.status_code, 200, getattr(response, "data", response.content))
        self.assertIn("data", response.data)
        data = response.data["data"]
        self.assertIsInstance(data, dict)
        return data["report"] if "report" in data else data

    def assert_unfinished(self, interview):
        interview.refresh_from_db()
        self.assertEqual(interview.status, InterviewStatus.IN_PROGRESS)
        self.assertIsNone(interview.completed_at)
        self.assertFalse(self.report_model().objects.filter(interview=interview).exists())

    def test_model_has_the_report_fields(self):
        fields = {field.name for field in self.report_model()._meta.get_fields()}
        self.assertTrue({"id", "interview", "overall_score", "maximum_score", "performance_level",
                         "category_scores", "strengths", "weaknesses", "recommendations", "created_at"} <= fields)

    def test_complete_persists_weighted_report_and_results(self):
        interview = self.interview(category="MIXED")
        self.populate(interview)
        report = self.report_data(self.client.post(self.url(interview, "complete")))
        self.assertEqual(Decimal(str(report["overall_score"])), Decimal("30"))
        self.assertEqual(Decimal(str(report["maximum_score"])), Decimal("50"))
        self.assertEqual(Decimal(str(report["percentage"])), Decimal("60"))
        self.assertTrue(report["performance_level"])
        self.assertTrue(report["created_at"])
        self.assertEqual(set(report["category_scores"]), {"MIXED"})
        category = report["category_scores"]["MIXED"]
        for field, value in (("score", 30), ("maximum_score", 50), ("percentage", 60)):
            self.assertEqual(Decimal(str(category[field])), Decimal(value))
        for field, label in (("strengths", "strength"), ("weaknesses", "weakness"),
                             ("recommendations", "recommendation")):
            self.assertIsInstance(report[field], list)
            self.assertCountEqual(report[field], [f"{label} {i}" for i in range(1, 6)])
        interview.refresh_from_db()
        self.assertEqual(interview.status, InterviewStatus.COMPLETED)
        self.assertIsNotNone(interview.completed_at)
        stored = self.report_model().objects.get(interview=interview)
        self.assertEqual(str(stored.pk), str(report["id"]))
        self.assertEqual(stored.overall_score, Decimal("30"))
        self.assertEqual(stored.maximum_score, Decimal("50"))
        self.assertEqual(stored.category_scores, report["category_scores"])
        for field in ("performance_level", "strengths", "weaknesses", "recommendations"):
            self.assertEqual(getattr(stored, field), report[field])
        self.assertIsNotNone(stored.created_at)
        self.assertEqual(self.report_data(self.client.get(self.url(interview, "results"))), report)
        self.client.force_authenticate(user=self.other)
        self.assertEqual(self.client.get(self.url(interview, "results")).status_code, 404)
        self.assertEqual(self.client.post(self.url(interview, "complete")).status_code, 404)
        self.gemini.assert_not_called()

    def test_completed_retry_is_an_immutable_snapshot(self):
        interview = self.interview()
        questions = self.populate(interview)
        first = self.report_data(self.client.post(self.url(interview, "complete")))
        interview.refresh_from_db()
        completed_at = interview.completed_at
        Evaluation.objects.filter(answer__question=questions[0]).update(
            score=0, strengths=["changed"], weaknesses=[], recommendations=[])
        Question.objects.filter(pk=questions[0].pk).update(max_score=20)
        retry = self.report_data(self.client.post(self.url(interview, "complete")))
        results = self.report_data(self.client.get(self.url(interview, "results")))
        self.assertEqual(retry, first)
        self.assertEqual(results, first)
        interview.refresh_from_db()
        self.assertEqual(interview.completed_at, completed_at)
        self.assertEqual(self.report_model().objects.filter(interview=interview).count(), 1)
        self.gemini.assert_not_called()

    def test_completion_requires_in_progress(self):
        for status in (InterviewStatus.DRAFT, InterviewStatus.GENERATING, InterviewStatus.READY):
            with self.subTest(status=status):
                interview = self.interview(status=status)
                self.populate(interview)
                response = self.client.post(self.url(interview, "complete"))
                self.assertEqual(response.status_code, 409, getattr(response, "data", response.content))
                interview.refresh_from_db()
                self.assertEqual(interview.status, status)
                self.assertIsNone(interview.completed_at)
                self.assertFalse(self.report_model().objects.filter(interview=interview).exists())

    def test_completion_requires_exactly_the_configured_question_count(self):
        for count in (4, 6):
            with self.subTest(count=count):
                interview = self.interview()
                self.populate(interview, maxima=(10,) * count, scores=(5,) * count)
                response = self.client.post(self.url(interview, "complete"))
                self.assertEqual(response.status_code, 409, getattr(response, "data", response.content))
                self.assert_unfinished(interview)

    def test_completion_requires_every_answer_and_evaluation(self):
        for missing in ("answer", "evaluation"):
            with self.subTest(missing=missing):
                interview = self.interview()
                question = self.populate(interview)[-1]
                if missing == "answer":
                    Answer.objects.filter(question=question).delete()
                else:
                    Evaluation.objects.filter(answer__question=question).delete()
                response = self.client.post(self.url(interview, "complete"))
                self.assertEqual(response.status_code, 409, getattr(response, "data", response.content))
                self.assert_unfinished(interview)

    def test_out_of_range_text_scores_are_rejected(self):
        for score in (Decimal("-0.01"), Decimal("5.01")):
            with self.subTest(score=score):
                interview = self.interview()
                question = self.populate(interview)[0]
                Evaluation.objects.filter(answer__question=question).update(score=score)
                response = self.client.post(self.url(interview, "complete"))
                self.assertEqual(response.status_code, 409, getattr(response, "data", response.content))
                self.assert_unfinished(interview)

    def test_mcq_score_must_match_answer_key_not_just_be_in_range(self):
        for text, score in (("A", 0), ("A", 2), ("B", 5), ("B", 2)):
            with self.subTest(text=text, score=score):
                interview = self.interview(mode="MCQ")
                question = self.populate(interview, scores=(5, 0, 15, 0, 12))[0]
                Answer.objects.filter(question=question).update(text=text)
                Evaluation.objects.filter(answer__question=question).update(score=score)
                response = self.client.post(self.url(interview, "complete"))
                self.assertEqual(response.status_code, 409, getattr(response, "data", response.content))
                self.assert_unfinished(interview)

    def test_valid_mcq_scores_are_aggregated_without_gemini(self):
        interview = self.interview(mode="MCQ", category="HR")
        self.populate(interview, scores=(5, 0, 15, 0, 12))
        report = self.report_data(self.client.post(self.url(interview, "complete")))
        self.assertEqual(Decimal(str(report["overall_score"])), Decimal("32"))
        self.assertEqual(Decimal(str(report["maximum_score"])), Decimal("50"))
        self.assertEqual(Decimal(str(report["percentage"])), Decimal("64"))
        self.assertEqual(set(report["category_scores"]), {"HR"})
        self.gemini.assert_not_called()

    def test_end_to_end_mcq_submission_and_dashboard_routes(self):
        interview = self.interview(mode="MCQ")
        for order in range(1, 6):
            Question.objects.create(
                interview=interview, order=order, question_text=f"Question {order}",
                question_type="MCQ", max_score=10,
                options=[{"id": "A", "text": "Correct"}, {"id": "B", "text": "Wrong"}], correct_answer="A",
            )
        for order in range(1, 6):
            question = self.client.get(self.url(interview, "questions")).data["data"]["question"]
            self.assertEqual(question["order"], order)
            response = self.client.post(self.url(interview, "answers"),
                                        {"question_id": str(question["id"]), "answer": "A" if order < 5 else "B"}, format="json")
            self.assertEqual(response.status_code, 201)
        self.assertIsNone(self.client.get(self.url(interview, "questions")).data["data"]["question"])
        report = self.report_data(self.client.post(self.url(interview, "complete")))
        self.assertEqual(report["percentage"], 80.0)
        self.assertTrue(report["weaknesses"])
        self.assertTrue(report["recommendations"])
        dashboard = self.client.get("/api/reports/dashboard/").data["data"]
        self.assertEqual(dashboard["total_completed_interviews"], 1)
        self.assertEqual(dashboard["latest_score"], 80.0)
        history = self.client.get("/api/interviews/history/", {"status": "COMPLETED"}).data["data"]
        self.assertEqual(history["total"], 1)
        self.assertEqual(str(history["interviews"][0]["id"]), str(interview.pk))

    def test_authentication_and_ownership_apply_to_both_endpoints(self):
        interview = self.interview()
        self.populate(interview)
        for user, expected in ((self.other, 404), (None, 401)):
            self.client.force_authenticate(user=user)
            for method, action in (("post", "complete"), ("get", "results")):
                with self.subTest(user=user, action=action):
                    response = getattr(self.client, method)(self.url(interview, action))
                    self.assertEqual(response.status_code, expected, getattr(response, "data", response.content))
        self.client.force_authenticate(user=self.user)
        for method, action in (("post", "complete"), ("get", "results")):
            response = getattr(self.client, method)(f"/api/interviews/{uuid.uuid4()}/{action}/")
            self.assertEqual(response.status_code, 404)
        self.assert_unfinished(interview)

    def test_report_write_failure_rolls_back_report_and_completion(self):
        interview = self.interview()
        self.populate(interview)
        report_model = self.report_model()
        save = report_model.save

        def save_then_fail(instance, *args, **kwargs):
            save(instance, *args, **kwargs)
            raise DatabaseError("simulated report write failure")

        with patch.object(report_model, "save", autospec=True, side_effect=save_then_fail) as failing_save:
            try:
                response = self.client.post(self.url(interview, "complete"))
            except DatabaseError:
                pass
            else:
                self.assertGreaterEqual(response.status_code, 500)
        failing_save.assert_called_once()
        self.assert_unfinished(interview)
        self.assertEqual(Answer.objects.filter(question__interview=interview).count(), 5)
        self.assertEqual(Evaluation.objects.filter(answer__question__interview=interview).count(), 5)
