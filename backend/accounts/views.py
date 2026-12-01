from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from common.responses import success_response
from . import services
from .serializers import (LoginSerializer, LogoutSerializer, PasswordResetConfirmSerializer,
                          PasswordResetRequestSerializer, RefreshSerializer, RegisterSerializer, UserSerializer)

UserResponse = inline_serializer(name="UserResponse", fields={"data": UserSerializer()})
TokenResponse = inline_serializer(name="TokenResponse", fields={"data": inline_serializer(
    name="TokenPair", fields={"access": serializers.CharField(), "refresh": serializers.CharField()})})
MessageResponse = inline_serializer(name="MessageResponse", fields={"data": inline_serializer(
    name="Message", fields={"message": serializers.CharField()})})


class PublicAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get_authenticate_header(self, request):
        return "Bearer"


class RegisterView(PublicAPIView):
    @extend_schema(request=RegisterSerializer, responses={201: UserResponse})
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return success_response(UserSerializer(serializer.save()).data, status=status.HTTP_201_CREATED)


class LoginView(PublicAPIView):
    @extend_schema(request=LoginSerializer, responses={200: TokenResponse})
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        refresh = RefreshToken.for_user(serializer.validated_data["user"])
        return success_response({"access": str(refresh.access_token), "refresh": str(refresh)})


class TokenRefreshView(PublicAPIView):
    @extend_schema(request=RefreshSerializer, responses={200: TokenResponse})
    def post(self, request):
        serializer = RefreshSerializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except (TokenError, OutstandingToken.DoesNotExist) as exc:
            raise InvalidToken("Token is invalid or expired.") from exc
        return success_response(serializer.validated_data)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=LogoutSerializer, responses={200: MessageResponse})
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            services.logout(request.user, request.auth, serializer.validated_data["refresh"])
        except (TokenError, OutstandingToken.DoesNotExist) as exc:
            raise InvalidToken("Token is invalid or expired.") from exc
        return success_response({"message": "Logged out."})


class MeView(APIView):
    @extend_schema(responses={200: UserResponse})
    def get(self, request):
        return success_response(UserSerializer(request.user).data)


class PasswordResetView(PublicAPIView):
    @extend_schema(request=PasswordResetRequestSerializer, responses={200: MessageResponse})
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.request_password_reset(serializer.validated_data["email"])
        return success_response({"message": "If an eligible account exists, a reset email will be sent."})


class PasswordResetConfirmView(PublicAPIView):
    @extend_schema(request=PasswordResetConfirmSerializer, responses={200: MessageResponse})
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.confirm_password_reset(**serializer.validated_data)
        return success_response({"message": "Password reset successful."})
