from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from resumes.models import Resume
from .models import Interview, InterviewReport, Role


class InterviewCreateSerializer(serializers.ModelSerializer):
    resume = serializers.PrimaryKeyRelatedField(queryset=Resume.objects.none(), allow_null=True, required=False)
    total_questions = serializers.ChoiceField(choices=[5, 10, 15])

    class Meta:
        model = Interview
        fields = ("resume", "role", "custom_role", "experience_level", "interview_mode", "category", "difficulty", "total_questions")

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            fields["resume"].queryset = Resume.objects.filter(user=request.user)
        return fields

    def validate(self, attrs):
        custom_role = attrs.get("custom_role", "").strip()
        if attrs["role"] == Role.CUSTOM and not custom_role:
            raise serializers.ValidationError({"custom_role": "A custom role is required when role is Custom."})
        if attrs["role"] != Role.CUSTOM and custom_role:
            raise serializers.ValidationError({"custom_role": "Only allowed when role is Custom."})
        attrs["custom_role"] = custom_role
        return attrs


class InterviewSerializer(serializers.ModelSerializer):
    question_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Interview
        fields = ("id", "resume", "role", "custom_role", "experience_level", "interview_mode", "category", "difficulty", "total_questions", "status", "generation_status", "generation_error", "started_at", "completed_at", "question_count")
        read_only_fields = fields


class QuestionOptionSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    text = serializers.CharField(read_only=True)


class CandidateQuestionSerializer(serializers.Serializer):
    id = serializers.UUIDField(read_only=True)
    question_text = serializers.CharField(read_only=True)
    question_type = serializers.ChoiceField(choices=["MCQ", "TEXT"], read_only=True)
    options = QuestionOptionSerializer(many=True, read_only=True)
    max_score = serializers.IntegerField(read_only=True)
    order = serializers.IntegerField(read_only=True)


class InterviewReportSerializer(serializers.ModelSerializer):
    percentage = serializers.SerializerMethodField()

    class Meta:
        model = InterviewReport
        fields = ("id", "interview", "overall_score", "maximum_score", "percentage", "performance_level",
                  "category_scores", "strengths", "weaknesses", "recommendations", "created_at")
        read_only_fields = fields

    @extend_schema_field(serializers.FloatField())
    def get_percentage(self, obj):
        return float(round(obj.overall_score * 100 / obj.maximum_score, 2))
