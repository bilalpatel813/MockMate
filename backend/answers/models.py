import uuid

from django.db import models


class Answer(models.Model):
    question = models.OneToOneField("questions.Question", on_delete=models.CASCADE, related_name="answer")
    text = models.TextField()


class Evaluation(models.Model):
    answer = models.OneToOneField(Answer, on_delete=models.CASCADE, related_name="evaluation")
    score = models.DecimalField(max_digits=6, decimal_places=2)
    strengths = models.JSONField(default=list)
    weaknesses = models.JSONField(default=list)
    recommendations = models.JSONField(default=list)


class EvaluationAttempt(models.Model):
    question = models.OneToOneField("questions.Question", on_delete=models.CASCADE, related_name="evaluation_attempt")
    token = models.UUIDField(default=uuid.uuid4)
    started_at = models.DateTimeField()
