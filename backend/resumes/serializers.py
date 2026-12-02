from rest_framework import serializers

from .models import Resume, ResumeAnalysis
from .services import extract_pdf


class ResumeUploadSerializer(serializers.Serializer):
    file = serializers.FileField(write_only=True)
    target_role = serializers.CharField(max_length=120, required=False, allow_blank=False, trim_whitespace=True)

    def validate_target_role(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Enter a target role.")
        return value

    def validate_file(self, file):
        self.extracted_text = extract_pdf(file)
        return file


class ResumeAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeAnalysis
        fields = (
            "id", "target_role", "summary", "skills", "education", "experience",
            "projects", "strengths", "missing_skills", "suggested_topics",
            "overall_score", "score_breakdown", "weaknesses", "skill_gaps",
            "project_evaluations", "ats_feedback", "recommendations",
            "learning_roadmap", "analysis_status", "error_code",
        )
        read_only_fields = fields


class ResumeSerializer(serializers.ModelSerializer):
    analysis = ResumeAnalysisSerializer(read_only=True, allow_null=True)

    class Meta:
        model = Resume
        fields = ("id", "processing_status", "uploaded_at", "analysis")
        read_only_fields = fields
