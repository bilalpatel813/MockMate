from datetime import date

from rest_framework import serializers
from django.db import transaction
from django.urls import reverse

from common.constants import DEFAULT_MAX_UPLOAD_BYTES
from .models import CandidateProfile


class CandidateProfileSerializer(serializers.ModelSerializer):
    profile_image = serializers.ImageField(required=False, allow_null=True, write_only=True)

    class Meta:
        model = CandidateProfile
        fields = ("id", "user", "phone", "bio", "education", "college", "graduation_year", "skills", "experience_level", "projects", "profile_image")
        read_only_fields = ("id", "user")

    def validate_phone(self, value):
        if value and (len(value) > 30 or any(c not in "+0123456789 ()-." for c in value)):
            raise serializers.ValidationError("Use digits and common phone punctuation only.")
        return value

    def validate_bio(self, value):
        if len(value) > 5000:
            raise serializers.ValidationError("Bio must be at most 5000 characters.")
        return value

    def validate_graduation_year(self, value):
        if value is not None and not 1900 <= value <= date.today().year + 10:
            raise serializers.ValidationError("Enter a valid graduation year.")
        return value

    def validate_skills(self, value):
        if not isinstance(value, list) or len(value) > 100 or any(not isinstance(v, str) or not v.strip() or len(v) > 100 for v in value):
            raise serializers.ValidationError("Skills must be a list of up to 100 non-empty strings, each at most 100 characters.")
        return value

    def validate_projects(self, value):
        if not isinstance(value, list) or len(value) > 100 or any(not isinstance(v, dict) for v in value):
            raise serializers.ValidationError("Projects must be a list of up to 100 objects.")
        return value

    def validate_profile_image(self, value):
        if value is not None and value.size > DEFAULT_MAX_UPLOAD_BYTES:
            raise serializers.ValidationError("File exceeds the maximum size of 5 MiB.")
        return value

    def update(self, instance, validated_data):
        old_image = instance.profile_image if "profile_image" in validated_data else None
        result = super().update(instance, validated_data)
        if old_image and old_image.name != result.profile_image.name:
            transaction.on_commit(lambda: old_image.delete(save=False))
        return result

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        path = reverse("profile-image") if instance.profile_image else None
        data["profile_image"] = request.build_absolute_uri(path) if request and path else path
        return data


class CandidateProfileResponseSerializer(CandidateProfileSerializer):
    profile_image = serializers.URLField(read_only=True, allow_null=True)
