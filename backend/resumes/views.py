from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.views import APIView

from common.responses import success_response
from .models import Resume, ResumeAnalysis
from .serializers import ResumeSerializer, ResumeUploadSerializer
from .services import create_resume, process_resume

ResumeResponse = inline_serializer(name="ResumeResponse", fields={"data": ResumeSerializer()})


class ResumeUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(request=ResumeUploadSerializer, responses={201: ResumeResponse})
    def post(self, request):
        serializer = ResumeUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        resume = create_resume(
            request.user,
            serializer.validated_data["file"],
            serializer.extracted_text,
            serializer.validated_data.get("target_role", "General Software Developer"),
        )
        resume = process_resume(resume.id, request.user)
        # Keep HTTP 201 even when the AI provider fails; status/error_code describe that failure.
        return success_response(ResumeSerializer(resume).data, status=201)


class ResumeAnalyzeView(APIView):
    @extend_schema(request=None, responses={200: ResumeResponse})
    def post(self, request, resume_id):
        resume = get_object_or_404(Resume, pk=resume_id, user=request.user)
        resume = process_resume(resume.id, request.user)
        return success_response(ResumeSerializer(resume).data)


class ResumeAnalysisView(APIView):
    @extend_schema(responses={200: ResumeResponse})
    def get(self, request, resume_id):
        resume = get_object_or_404(
            Resume.objects.select_related("analysis"), pk=resume_id, user=request.user
        )
        return success_response(ResumeSerializer(resume).data)
