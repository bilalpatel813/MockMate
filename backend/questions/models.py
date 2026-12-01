import uuid

from django.db import models
from interviews.models import InterviewMode


class Question(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    interview = models.ForeignKey("interviews.Interview", on_delete=models.CASCADE, related_name="questions")
    question_text = models.TextField()
    question_type = models.CharField(max_length=10, choices=InterviewMode.choices)
    options = models.JSONField(default=list)
    correct_answer = models.CharField(max_length=20, blank=True)
    expected_concepts = models.JSONField(default=list)
    evaluation_criteria = models.JSONField(default=list)
    max_score = models.PositiveSmallIntegerField(default=10)
    order = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["interview", "order"], name="question_unique_interview_order"),
            models.CheckConstraint(condition=models.Q(order__gte=1), name="question_positive_order"),
            models.CheckConstraint(condition=models.Q(max_score__gte=1, max_score__lte=100), name="question_valid_max_score"),
        ]
