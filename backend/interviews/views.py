from django.db.models import Count
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.views import APIView

from common.responses import success_response
from questions.serializers import CandidateQuestionSerializer
from questions.services import get_current_question
from .models import Interview, InterviewStatus
from .serializers import InterviewCreateSerializer, InterviewReportSerializer, InterviewSerializer
from .services import InterviewConflict, complete_interview, generate_interview, start_interview

InterviewResponse = inline_serializer(name="InterviewResponse", fields={"data": InterviewSerializer()})
QuestionResponse = inline_serializer(name="CurrentQuestionResponse", fields={"data": inline_serializer(
    name="CurrentQuestionData", fields={"question": CandidateQuestionSerializer(allow_null=True)})})
ErrorResponse = inline_serializer(name="InterviewErrorResponse", fields={"error": inline_serializer(
    name="InterviewError", fields={"code": serializers.CharField(), "details": serializers.JSONField()})})
ReportResponse = inline_serializer(name="InterviewReportResponse", fields={"data": InterviewReportSerializer()})


def serialize_interview(interview):
    interview.question_count = interview.questions.count()
    return InterviewSerializer(interview).data


class InterviewCreateView(APIView):
    @extend_schema(request=InterviewCreateSerializer, responses={201: InterviewResponse, 400: ErrorResponse, 401: ErrorResponse})
    def post(self, request):
        serializer = InterviewCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        interview = serializer.save(user=request.user)
        return success_response(serialize_interview(interview), status=201)


class InterviewDetailView(APIView):
    @extend_schema(responses={200: InterviewResponse, 401: ErrorResponse, 404: ErrorResponse})
    def get(self, request, interview_id):
        interview = get_object_or_404(Interview.objects.annotate(question_count=Count("questions")), pk=interview_id, user=request.user)
        return success_response(InterviewSerializer(interview).data)


class InterviewGenerateView(APIView):
    @extend_schema(request=None, responses={200: InterviewResponse, 401: ErrorResponse, 404: ErrorResponse, 409: ErrorResponse})
    def post(self, request, interview_id):
        get_object_or_404(Interview, pk=interview_id, user=request.user)
        interview = generate_interview(interview_id, request.user)
        return success_response(serialize_interview(interview))


class InterviewPreviewView(InterviewDetailView):
    pass


class InterviewStartView(APIView):
    @extend_schema(request=None, responses={200: InterviewResponse, 401: ErrorResponse, 404: ErrorResponse, 409: ErrorResponse})
    def post(self, request, interview_id):
        get_object_or_404(Interview, pk=interview_id, user=request.user)
        interview = start_interview(interview_id, request.user)
        return success_response(serialize_interview(interview))


class InterviewQuestionsView(APIView):
    @extend_schema(responses={200: QuestionResponse, 401: ErrorResponse, 404: ErrorResponse, 409: ErrorResponse})
    def get(self, request, interview_id):
        interview = get_object_or_404(Interview, pk=interview_id, user=request.user)
        if interview.status != InterviewStatus.IN_PROGRESS:
            raise InterviewConflict("Start the interview before requesting a question.")
        question = get_current_question(interview)
        return success_response({"question": CandidateQuestionSerializer(question).data if question else None})


class InterviewCompleteView(APIView):
    @extend_schema(request=None, responses={200: ReportResponse, 401: ErrorResponse, 404: ErrorResponse, 409: ErrorResponse})
    def post(self, request, interview_id):
        get_object_or_404(Interview, pk=interview_id, user=request.user)
        return success_response(InterviewReportSerializer(complete_interview(interview_id, request.user)).data)


class InterviewResultsView(APIView):
    @extend_schema(responses={200: ReportResponse, 401: ErrorResponse, 404: ErrorResponse, 409: ErrorResponse})
    def get(self, request, interview_id):
        interview = get_object_or_404(Interview, pk=interview_id, user=request.user)
        if interview.status != InterviewStatus.COMPLETED or not hasattr(interview, "report"):
            raise InterviewConflict("A completed report is not available.")
        return success_response(InterviewReportSerializer(interview.report).data)
