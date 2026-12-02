import uuid

from django.conf import settings
from django.db import models


def resume_file_path(instance, filename):
    return f"resumes/{instance.user_id}/{uuid.uuid4().hex}.pdf"


class ProcessingStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    PROCESSING = "processing", "Processing"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"


class Resume(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="resumes")
    file = models.FileField(upload_to=resume_file_path)
    extracted_text = models.TextField()
    processing_status = models.CharField(max_length=20, choices=ProcessingStatus.choices, default=ProcessingStatus.PENDING)
    processing_started_at = models.DateTimeField(null=True, blank=True)
    processing_attempt = models.UUIDField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)


class ResumeAnalysis(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    resume = models.OneToOneField(Resume, on_delete=models.CASCADE, related_name="analysis")
    target_role = models.CharField(max_length=120, blank=True, default="General Software Developer")
    summary = models.TextField(blank=True)
    skills = models.JSONField(default=list)
    education = models.JSONField(default=list)
    experience = models.JSONField(default=list)
    projects = models.JSONField(default=list)
    strengths = models.JSONField(default=list)
    missing_skills = models.JSONField(default=list)
    suggested_topics = models.JSONField(default=list)
    overall_score = models.PositiveSmallIntegerField(null=True, blank=True)
    score_breakdown = models.JSONField(default=dict)
    weaknesses = models.JSONField(default=list)
    skill_gaps = models.JSONField(default=list)
    project_evaluations = models.JSONField(default=list)
    ats_feedback = models.JSONField(default=list)
    recommendations = models.JSONField(default=list)
    learning_roadmap = models.JSONField(default=list)
    analysis_status = models.CharField(max_length=20, choices=ProcessingStatus.choices, default=ProcessingStatus.PENDING)
    error_code = models.CharField(max_length=40, blank=True)
    source_hash = models.CharField(max_length=64, blank=True)
