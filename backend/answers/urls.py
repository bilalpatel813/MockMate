from django.urls import path

from .views import AnswerView

urlpatterns = [path("<uuid:interview_id>/answers/", AnswerView.as_view(), name="answer-create")]
