from django.urls import path

from .analytics import InterviewHistoryView
from .views import (InterviewCompleteView, InterviewCreateView, InterviewDetailView, InterviewGenerateView,
                    InterviewPreviewView, InterviewQuestionsView, InterviewResultsView, InterviewStartView)

urlpatterns = [
    path("", InterviewCreateView.as_view(), name="interview-create"),
    path("history/", InterviewHistoryView.as_view(), name="interview-history"),
    path("<uuid:interview_id>/", InterviewDetailView.as_view(), name="interview-detail"),
    path("<uuid:interview_id>/generate/", InterviewGenerateView.as_view(), name="interview-generate"),
    path("<uuid:interview_id>/preview/", InterviewPreviewView.as_view(), name="interview-preview"),
    path("<uuid:interview_id>/start/", InterviewStartView.as_view(), name="interview-start"),
    path("<uuid:interview_id>/questions/", InterviewQuestionsView.as_view(), name="interview-questions"),
    path("<uuid:interview_id>/complete/", InterviewCompleteView.as_view(), name="interview-complete"),
    path("<uuid:interview_id>/results/", InterviewResultsView.as_view(), name="interview-results"),
]
