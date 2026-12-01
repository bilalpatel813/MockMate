from django.urls import path

from .views import (InterviewCreateView, InterviewDetailView, InterviewGenerateView,
                    InterviewPreviewView, InterviewQuestionsView, InterviewStartView)

urlpatterns = [
    path("", InterviewCreateView.as_view(), name="interview-create"),
    path("<uuid:interview_id>/", InterviewDetailView.as_view(), name="interview-detail"),
    path("<uuid:interview_id>/generate/", InterviewGenerateView.as_view(), name="interview-generate"),
    path("<uuid:interview_id>/preview/", InterviewPreviewView.as_view(), name="interview-preview"),
    path("<uuid:interview_id>/start/", InterviewStartView.as_view(), name="interview-start"),
    path("<uuid:interview_id>/questions/", InterviewQuestionsView.as_view(), name="interview-questions"),
]
