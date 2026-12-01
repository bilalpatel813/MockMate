from django.http import FileResponse, Http404
from drf_spectacular.utils import OpenApiTypes, extend_schema, inline_serializer
from PIL import Image
from rest_framework.views import APIView

from common.responses import success_response
from .models import CandidateProfile
from .serializers import CandidateProfileResponseSerializer, CandidateProfileSerializer

ProfileResponse = inline_serializer(name="ProfileResponse", fields={"data": CandidateProfileResponseSerializer()})


class ProfileView(APIView):
    def get_profile(self, request):
        profile, _ = CandidateProfile.objects.get_or_create(user=request.user)
        return profile

    @extend_schema(responses={200: ProfileResponse})
    def get(self, request):
        return success_response(CandidateProfileSerializer(self.get_profile(request), context={"request": request}).data)

    @extend_schema(request=CandidateProfileSerializer, responses={200: ProfileResponse})
    def patch(self, request):
        serializer = CandidateProfileSerializer(self.get_profile(request), data=request.data, partial=True, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(serializer.data)


class ProfileImageView(APIView):
    @extend_schema(responses={(200, "image/*"): OpenApiTypes.BINARY})
    def get(self, request):
        profile = CandidateProfile.objects.filter(user=request.user).first()
        if not profile or not profile.profile_image:
            raise Http404
        try:
            image_file = profile.profile_image.open("rb")
            with Image.open(image_file) as image:
                content_type = Image.MIME.get(image.format, "application/octet-stream")
            image_file.open("rb")
        except (OSError, ValueError):
            raise Http404
        response = FileResponse(image_file, content_type=content_type)
        response["X-Content-Type-Options"] = "nosniff"
        response["Cache-Control"] = "private, no-store"
        return response
