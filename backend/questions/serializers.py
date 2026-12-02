from rest_framework import serializers

from interviews.models import InterviewMode


class QuestionOptionSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    text = serializers.CharField(read_only=True)


# Candidate-facing question: never expose correct_answer, expected_concepts or evaluation_criteria.
class CandidateQuestionSerializer(serializers.Serializer):
    id = serializers.UUIDField(read_only=True)
    question_text = serializers.CharField(read_only=True)
    question_type = serializers.ChoiceField(choices=InterviewMode.values, read_only=True)
    options = QuestionOptionSerializer(many=True, read_only=True)
    max_score = serializers.IntegerField(read_only=True)
    order = serializers.IntegerField(read_only=True)
