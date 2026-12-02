from tempfile import TemporaryDirectory
from unittest.mock import patch

import pymupdf
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework.test import APITestCase

from ai.validators import ResumeAnalysisResult


def make_pdf():
    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((72, 72), "Python developer. Built a Django API project.")
        return document.tobytes()


@override_settings(GEMINI_API_KEY="test-key", GEMINI_TIMEOUT_SECONDS=5)
class ResumeRoleAssessmentTests(APITestCase):
    def setUp(self):
        self.media = TemporaryDirectory()
        self.addCleanup(self.media.cleanup)
        self.settings_override = override_settings(MEDIA_ROOT=self.media.name)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.user = get_user_model().objects.create_user(
            "role-test@example.com", "valid-password-123"
        )
        self.client.force_authenticate(self.user)
        self.result = ResumeAnalysisResult(
            summary="Python developer.",
            skills=["Python"],
            projects=["Built a Django API project."],
            overall_score=78,
            score_breakdown={
                "technical_skills": 80,
                "projects": 75,
                "experience": 65,
                "education": 70,
                "ats_quality": 82,
            },
            weaknesses=["Add measurable outcomes to project descriptions."],
            skill_gaps=["Automated testing"],
            project_evaluations=["Django API project: explain architecture and testing."],
            ats_feedback=["Use consistent section headings."],
            recommendations=["Add API testing evidence."],
            learning_roadmap=["Build automated API tests and document coverage."],
        )

    @patch("resumes.services.analyze_resume")
    def test_role_and_advanced_report_are_returned_in_frontend_shape(self, analyze):
        analyze.return_value = self.result
        upload = SimpleUploadedFile(
            "resume.pdf", make_pdf(), content_type="application/pdf"
        )
        response = self.client.post(
            "/api/resumes/upload/",
            {"file": upload, "target_role": "Python Backend Developer"},
            format="multipart",
        )
        self.assertEqual(response.status_code, 201)
        data = response.data["data"]
        analysis = data["analysis"]
        self.assertEqual(analysis["target_role"], "Python Backend Developer")
        self.assertEqual(analysis["overall_score"], 78)
        self.assertEqual(analysis["score_breakdown"]["technical_skills"], 80)
        self.assertEqual(analysis["skill_gaps"][0]["skill"], "Automated testing")
        self.assertEqual(analysis["skill_gaps"][0]["status"], "not_found")
        self.assertEqual(analysis["project_evaluations"][0]["assessment"],
                         "Django API project: explain architecture and testing.")
        self.assertEqual(analysis["learning_roadmap"][0]["title"],
                         "Build automated API tests and document coverage.")
        analyze.assert_called_once()
        self.assertEqual(analyze.call_args.kwargs["target_role"], "Python Backend Developer")

    @patch("resumes.services.analyze_resume")
    def test_legacy_upload_without_target_role_still_works(self, analyze):
        analyze.return_value = self.result
        upload = SimpleUploadedFile(
            "resume.pdf", make_pdf(), content_type="application/pdf"
        )
        response = self.client.post(
            "/api/resumes/upload/", {"file": upload}, format="multipart"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.data["data"]["analysis"]["target_role"],
            "General Software Developer",
        )

    def test_invalid_target_role_is_rejected(self):
        upload = SimpleUploadedFile(
            "resume.pdf", make_pdf(), content_type="application/pdf"
        )
        response = self.client.post(
            "/api/resumes/upload/",
            {"file": upload, "target_role": "x" * 121},
            format="multipart",
        )
        self.assertEqual(response.status_code, 400)
