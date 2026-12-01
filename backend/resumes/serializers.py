from rest_framework import serializers

from .models import Resume, ResumeAnalysis
from .services import extract_pdf


class ResumeUploadSerializer(serializers.Serializer):
    file = serializers.FileField(write_only=True)

    def validate_file(self, file):
        self.extracted_text = extract_pdf(file)
        return file


class ResumeAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeAnalysis
        fields = ("id", "summary", "skills", "education", "experience", "projects", "strengths", "missing_skills", "suggested_topics", "analysis_status", "error_code")
        read_only_fields = fields


class ResumeSerializer(serializers.ModelSerializer):
    analysis = ResumeAnalysisSerializer(read_only=True, allow_null=True)

    class Meta:
        model = Resume
        fields = ("id", "processing_status", "uploaded_at", "analysis")
        read_only_fields = fields
