from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework.views import APIView

from common.responses import success_response
from interviews.models import Interview
from interviews.views import ErrorResponse
from .serializers import AnswerSerializer, AnswerSubmissionSerializer
from .services import submit_answer

AnswerResponse = inline_serializer(name="AnswerResponse", fields={"data": AnswerSerializer()})


class AnswerView(APIView):
    @extend_schema(request=AnswerSubmissionSerializer, responses={200: AnswerResponse, 201: AnswerResponse,
                   400: ErrorResponse, 401: ErrorResponse, 404: ErrorResponse, 409: ErrorResponse, 503: ErrorResponse})
    def post(self, request, interview_id):
        get_object_or_404(Interview, pk=interview_id, user=request.user)
        serializer = AnswerSubmissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        answer, created = submit_answer(interview_id, request.user, **{
            "question_id": serializer.validated_data["question_id"], "text": serializer.validated_data["answer"],
        })
        return success_response(AnswerSerializer(answer).data, status=201 if created else 200)
