from rest_framework import serializers

from .models import Answer, Evaluation


class AnswerSubmissionSerializer(serializers.Serializer):
    question_id = serializers.UUIDField()
    answer = serializers.CharField(max_length=20000, trim_whitespace=True)

    def to_internal_value(self, data):
        if isinstance(data, dict) and set(data) - {"question_id", "answer"}:
            raise serializers.ValidationError({"non_field_errors": ["Only question_id and answer are accepted."]})
        if isinstance(data, dict) and "answer" in data and not isinstance(data["answer"], str):
            raise serializers.ValidationError({"answer": "Must be a string."})
        return super().to_internal_value(data)

    def validate_answer(self, value):
        if "\x00" in value:
            raise serializers.ValidationError("Null characters are not allowed.")
        return value


class EvaluationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evaluation
        fields = ("score", "strengths", "weaknesses", "recommendations")


class AnswerSerializer(serializers.ModelSerializer):
    question_id = serializers.UUIDField(read_only=True)
    evaluation = EvaluationSerializer(read_only=True)

    class Meta:
        model = Answer
        fields = ("id", "question_id", "text", "evaluation")
