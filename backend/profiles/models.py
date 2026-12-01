import uuid

from django.conf import settings
from django.db import models


def profile_image_path(instance, filename):
    # Never use a supplied filename as a storage path.
    return f"profile_images/{instance.user_id}/{uuid.uuid4().hex}"


class CandidateProfile(models.Model):
    class ExperienceLevel(models.TextChoices):
        FRESHER = "fresher", "Fresher"
        EXPERIENCED = "experienced", "Experienced"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="candidate_profile")
    phone = models.CharField(max_length=30, blank=True)
    bio = models.TextField(blank=True)
    education = models.CharField(max_length=255, blank=True)
    college = models.CharField(max_length=255, blank=True)
    graduation_year = models.PositiveSmallIntegerField(null=True, blank=True)
    skills = models.JSONField(default=list, blank=True)
    experience_level = models.CharField(max_length=20, choices=ExperienceLevel.choices, default=ExperienceLevel.FRESHER)
    projects = models.JSONField(default=list, blank=True)
    profile_image = models.ImageField(upload_to=profile_image_path, null=True, blank=True)
