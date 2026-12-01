from django.urls import path

from .views import ResumeAnalysisView, ResumeAnalyzeView, ResumeUploadView

urlpatterns = [
    path("upload/", ResumeUploadView.as_view(), name="resume-upload"),
    path("<uuid:resume_id>/analyze/", ResumeAnalyzeView.as_view(), name="resume-analyze"),
    path("<uuid:resume_id>/analysis/", ResumeAnalysisView.as_view(), name="resume-analysis"),
]
