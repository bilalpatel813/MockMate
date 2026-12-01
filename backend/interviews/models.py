import uuid

from django.conf import settings
from django.db import models


class Role(models.TextChoices):
    PYTHON = "Python Developer", "Python Developer"
    JAVA = "Java Developer", "Java Developer"
    FRONTEND = "Frontend Developer", "Frontend Developer"
    BACKEND = "Backend Developer", "Backend Developer"
    FULL_STACK = "Full Stack Developer", "Full Stack Developer"
    DATA_ANALYST = "Data Analyst", "Data Analyst"
    MACHINE_LEARNING = "Machine Learning Engineer", "Machine Learning Engineer"
    CUSTOM = "Custom", "Custom"


class ExperienceLevel(models.TextChoices):
    FRESHER = "FRESHER", "Fresher"
    STUDENT = "STUDENT", "Student"
    ZERO_TO_ONE = "0-1", "0-1 years"
    ONE_TO_THREE = "1-3", "1-3 years"
    THREE_PLUS = "3+", "3+ years"


class InterviewMode(models.TextChoices):
    MCQ = "MCQ", "MCQ"
    TEXT = "TEXT", "Text"


class Category(models.TextChoices):
    TECHNICAL = "TECHNICAL", "Technical"
    HR = "HR", "HR"
    MIXED = "MIXED", "Mixed"


class Difficulty(models.TextChoices):
    BEGINNER = "BEGINNER", "Beginner"
    INTERMEDIATE = "INTERMEDIATE", "Intermediate"
    ADVANCED = "ADVANCED", "Advanced"


class InterviewStatus(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    GENERATING = "GENERATING", "Generating"
    READY = "READY", "Ready"
    IN_PROGRESS = "IN_PROGRESS", "In progress"
    COMPLETED = "COMPLETED", "Completed"


class GenerationStatus(models.TextChoices):
    NOT_STARTED = "NOT_STARTED", "Not started"
    PROCESSING = "PROCESSING", "Processing"
    COMPLETED = "COMPLETED", "Completed"
    FAILED = "FAILED", "Failed"


class Interview(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="interviews")
    resume = models.ForeignKey("resumes.Resume", null=True, blank=True, on_delete=models.SET_NULL, related_name="interviews")
    role = models.CharField(max_length=40, choices=Role.choices)
    custom_role = models.CharField(max_length=120, blank=True)
    experience_level = models.CharField(max_length=10, choices=ExperienceLevel.choices)
    interview_mode = models.CharField(max_length=10, choices=InterviewMode.choices)
    category = models.CharField(max_length=15, choices=Category.choices)
    difficulty = models.CharField(max_length=15, choices=Difficulty.choices)
    total_questions = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=15, choices=InterviewStatus.choices, default=InterviewStatus.DRAFT)
    generation_status = models.CharField(max_length=15, choices=GenerationStatus.choices, default=GenerationStatus.NOT_STARTED)
    generation_error = models.CharField(max_length=40, blank=True)
    generation_started_at = models.DateTimeField(null=True, blank=True)
    generation_attempt = models.UUIDField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(total_questions__in=[5, 10, 15]), name="interview_valid_question_count")]


class InterviewReport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    interview = models.OneToOneField(Interview, on_delete=models.CASCADE, related_name="report")
    overall_score = models.DecimalField(max_digits=8, decimal_places=2)
    maximum_score = models.DecimalField(max_digits=8, decimal_places=2)
    performance_level = models.CharField(max_length=30)
    category_scores = models.JSONField(default=dict)
    strengths = models.JSONField(default=list)
    weaknesses = models.JSONField(default=list)
    recommendations = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
