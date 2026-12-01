from datetime import datetime, timezone as dt_timezone
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import connection, models
from django.test import override_settings
from django.urls import path
from django.utils import timezone
from drf_spectacular.generators import SchemaGenerator
from rest_framework.test import APITransactionTestCase

from interviews import models as interview_models
from interviews.analytics import DashboardView, InterviewHistoryView
from interviews.models import Interview


urlpatterns = [
    path("dashboard/", DashboardView.as_view()),
    path("history/", InterviewHistoryView.as_view()),
]


# Exercise actual ORM queries before the separately developed model exists.
if not hasattr(interview_models, "InterviewReport"):
    class TestInterviewReport(models.Model):
        interview = models.ForeignKey(Interview, on_delete=models.CASCADE)
        overall_score = models.DecimalField(max_digits=10, decimal_places=2, null=True)
        maximum_score = models.DecimalField(max_digits=10, decimal_places=2, null=True)
        category_scores = models.JSONField(default=dict)
        created_at = models.DateTimeField(auto_now_add=True)

        class Meta:
            app_label = "interviews"
            db_table = "analytics_test_report"

    Report = TestInterviewReport
    TEMPORARY_REPORT = True
else:
    Report = interview_models.InterviewReport
    TEMPORARY_REPORT = False


@override_settings(ROOT_URLCONF=__name__, TIME_ZONE="UTC")
class AnalyticsTests(APITransactionTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if TEMPORARY_REPORT:
            with connection.schema_editor() as editor:
                editor.create_model(Report)
            cls.report_patch = patch.object(interview_models, "InterviewReport", Report, create=True)
            cls.report_patch.start()

    @classmethod
    def tearDownClass(cls):
        if TEMPORARY_REPORT:
            cls.report_patch.stop()
            with connection.schema_editor() as editor:
                editor.delete_model(Report)
        super().tearDownClass()

    def setUp(self):
        self.user = get_user_model().objects.create_user("analytics@example.com", "password-123")
        self.other = get_user_model().objects.create_user("other@example.com", "password-123")
        self.client.force_authenticate(self.user)

    def interview(self, **changes):
        values = {
            "user": self.user, "role": "Python Developer", "experience_level": "FRESHER",
            "interview_mode": "MCQ", "category": "TECHNICAL", "difficulty": "BEGINNER",
            "total_questions": 5, "status": "COMPLETED",
            "completed_at": datetime(2026, 1, 2, 12, tzinfo=dt_timezone.utc),
        }
        values.update(changes)
        return Interview.objects.create(**values)

    def report(self, interview, score="4", maximum="10", category_scores=None):
        return Report.objects.create(
            interview=interview, overall_score=score, maximum_score=maximum,
            category_scores=category_scores if category_scores is not None else {},
        )

    def test_authentication_and_empty_dashboard(self):
        data = self.client.get("/dashboard/").data["data"]
        self.assertEqual(data, {"total_completed_interviews": 0, "average_score": None, "highest_score": None,
                                "latest_score": None, "category_performance": [], "score_progression": [], "recent_interviews": []})
        self.client.force_authenticate(user=None)
        for url in ("/dashboard/", "/history/"):
            self.assertEqual(self.client.get(url).status_code, 401)

    def test_dashboard_normalizes_scores_and_weights_categories(self):
        older = self.interview(completed_at=datetime(2026, 1, 1, 8, tzinfo=dt_timezone.utc))
        newer = self.interview()
        self.report(older, "1", "2", {"TECHNICAL": {"score": 1, "maximum_score": 2, "percentage": 999}})
        self.report(newer, "8", "10", {"TECHNICAL": {"score": 8, "maximum_score": 10, "percentage": 1},
                                        "HR": {"score": 20, "maximum_score": 20, "percentage": 100}})
        foreign = self.interview(user=self.other)
        self.report(foreign, "100", "100")
        incomplete = self.interview(status="IN_PROGRESS")
        self.report(incomplete, "100", "100")
        self.interview()  # Completed without a report is excluded.
        data = self.client.get("/dashboard/").data["data"]
        self.assertEqual(data["total_completed_interviews"], 2)
        self.assertEqual((data["average_score"], data["highest_score"], data["latest_score"]), (65.0, 80.0, 80.0))
        self.assertEqual(data["category_performance"], [{"category": "TECHNICAL", "score": 9.0, "maximum_score": 12.0, "percentage": 75.0}])
        self.assertEqual([str(item["id"]) for item in data["score_progression"]], [str(older.pk), str(newer.pk)])
        self.assertEqual([item["percentage"] for item in data["score_progression"]], [50.0, 80.0])
        self.assertEqual([str(item["id"]) for item in data["recent_interviews"]], [str(newer.pk), str(older.pk)])

    def test_zero_maximum_and_missing_categories(self):
        interview = self.interview()
        self.report(interview, "4", "0", {"TECHNICAL": {"score": 4, "maximum_score": 0, "percentage": 99}})
        data = self.client.get("/dashboard/").data["data"]
        self.assertEqual(data["total_completed_interviews"], 1)
        self.assertIsNone(data["average_score"])
        self.assertIsNone(data["highest_score"])
        self.assertIsNone(data["latest_score"])
        self.assertIsNone(data["score_progression"][0]["percentage"])
        self.assertEqual(data["category_performance"], [])

    def test_decimal_rounding_and_latest_invalid_score(self):
        older = self.interview(completed_at=datetime(2026, 1, 1, tzinfo=dt_timezone.utc))
        newer = self.interview()
        self.report(older, "1.07", "40", {"TECHNICAL": {"score": "1.07", "maximum_score": "40"}})
        self.report(newer, "1", "0")
        data = self.client.get("/dashboard/").data["data"]
        self.assertEqual(data["average_score"], 2.68)
        self.assertEqual(data["highest_score"], 2.68)
        self.assertIsNone(data["latest_score"])
        self.assertEqual(data["category_performance"][0]["percentage"], 2.68)

    def test_recent_limit_and_stable_tie_order_with_nulls(self):
        items = [self.interview() for _ in range(6)]
        undated = self.interview(completed_at=None)
        for item in items + [undated]:
            self.report(item)
        data = self.client.get("/dashboard/").data["data"]
        descending = sorted((str(item.pk) for item in items), reverse=True)
        self.assertEqual([str(item["id"]) for item in data["recent_interviews"]], descending[:5])
        self.assertEqual([str(item["id"]) for item in data["score_progression"]], list(reversed(descending)) + [str(undated.pk)])

    def test_history_all_statuses_owner_and_combined_filters(self):
        wanted = self.interview(role="Java Developer", interview_mode="TEXT", difficulty="ADVANCED", status="COMPLETED")
        draft = self.interview(status="DRAFT", completed_at=None)
        self.interview(user=self.other)
        self.interview(completed_at=datetime(2026, 1, 3, 0, tzinfo=dt_timezone.utc))
        data = self.client.get("/history/").data["data"]
        self.assertEqual(data["total"], 3)
        self.assertEqual(str(data["interviews"][-1]["id"]), str(draft.pk))
        response = self.client.get("/history/", {"role": "Java Developer", "mode": "TEXT", "difficulty": "ADVANCED", "status": "COMPLETED", "date": "2026-01-02"})
        data = response.data["data"]
        self.assertEqual(data["total"], 1)
        self.assertEqual(str(data["interviews"][0]["id"]), str(wanted.pk))
        self.assertEqual(data["interviews"][0]["interview_mode"], "TEXT")
        self.assertEqual(self.client.get("/history/", {"date": "2026-01-02"}).data["data"]["total"], 1)
        self.assertEqual(self.client.get("/history/", {"status": "DRAFT", "date": "2026-01-02"}).data["data"]["total"], 0)

    def test_history_pagination_and_tie_order(self):
        items = [self.interview() for _ in range(5)]
        expected = sorted((str(item.pk) for item in items), reverse=True)
        for page in (1, 2, 3, 4):
            data = self.client.get("/history/", {"page": page, "page_size": 2}).data["data"]
            self.assertEqual((data["page"], data["page_size"], data["total"], data["total_pages"]), (page, 2, 5, 3))
            self.assertEqual([str(item["id"]) for item in data["interviews"]], expected[(page - 1) * 2:page * 2])

    def test_history_date_uses_current_timezone(self):
        self.interview(completed_at=datetime(2026, 1, 2, 1, tzinfo=dt_timezone.utc))
        with timezone.override("America/Los_Angeles"):
            self.assertEqual(self.client.get("/history/", {"date": "2026-01-01"}).data["data"]["total"], 1)
            self.assertEqual(self.client.get("/history/", {"date": "2026-01-02"}).data["data"]["total"], 0)

    def test_history_rejects_invalid_filters_and_pagination(self):
        for query in ({"role": "unknown"}, {"mode": "VOICE"}, {"difficulty": "EASY"},
                      {"status": "unknown"}, {"date": "2026-1-02"}, {"date": "2026-02-30"},
                      {"page": 0}, {"page": "1.5"}, {"page_size": 0}, {"page_size": 101},
                      {"unknown": "value"}):
            with self.subTest(query=query):
                response = self.client.get("/history/", query)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.data["error"]["code"], "invalid")
        self.assertEqual(self.client.get("/history/?page=1&page=2").status_code, 400)

    def test_schema_documents_responses_and_filters(self):
        schema = SchemaGenerator().get_schema(request=None, public=True)
        dashboard = schema["paths"]["/dashboard/"]["get"]
        history = schema["paths"]["/history/"]["get"]
        self.assertTrue({"200", "401"}.issubset(dashboard["responses"]))
        self.assertTrue({"200", "400", "401"}.issubset(history["responses"]))
        self.assertEqual({item["name"] for item in history["parameters"]}, {"role", "mode", "difficulty", "status", "date", "page", "page_size"})
        self.assertIn("category_performance", schema["components"]["schemas"]["Dashboard"]["properties"])
