import uuid
from types import SimpleNamespace

from django.contrib.auth import authenticate, get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from common.exceptions import exception_handler
from common.permissions import IsOwner
from common.validators import validate_upload_size


class FoundationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("Candidate@Example.COM", "strong-password-123")

    def test_user_has_uuid_and_authenticates_with_email(self):
        self.assertIsInstance(self.user.pk, uuid.UUID)
        self.assertEqual(self.user.email, "candidate@example.com")
        self.assertEqual(authenticate(email=self.user.email, password="strong-password-123"), self.user)
        self.assertNotEqual(self.user.password, "strong-password-123")

    def test_user_requires_email_and_superuser_flags(self):
        with self.assertRaises(ValueError):
            get_user_model().objects.create_user("")
        with self.assertRaises(ValueError):
            get_user_model().objects.create_superuser("a@example.com", "password", is_staff=False)

    def test_owner_permission(self):
        permission = IsOwner()
        request = SimpleNamespace(user=self.user)
        self.assertTrue(permission.has_object_permission(request, None, SimpleNamespace(user_id=self.user.pk)))
        self.assertFalse(permission.has_object_permission(request, None, SimpleNamespace(user_id=uuid.uuid4())))
        self.assertFalse(permission.has_object_permission(request, None, SimpleNamespace()))

    def test_error_envelope(self):
        response = exception_handler(DRFValidationError({"email": ["Invalid"]}), {})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["error"]["code"], "invalid")
        self.assertEqual(response.data["error"]["details"]["email"], ["Invalid"])

    def test_upload_size_validator(self):
        validate_upload_size(SimpleNamespace(size=5 * 1024 * 1024))
        with self.assertRaises(ValidationError):
            validate_upload_size(SimpleNamespace(size=5 * 1024 * 1024 + 1))

    def test_jwt_authentication(self):
        class ProtectedView(APIView):
            def get(self, request):
                from rest_framework.response import Response
                return Response({"user_id": str(request.user.pk)})

        token = str(RefreshToken.for_user(self.user).access_token)
        request = APIRequestFactory().get("/", HTTP_AUTHORIZATION=f"Bearer {token}")
        response = ProtectedView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user_id"], str(self.user.pk))
        self.assertEqual(ProtectedView.as_view()(APIRequestFactory().get("/")).status_code, 401)

    def test_schema_and_docs_available(self):
        self.assertEqual(self.client.get(reverse("schema")).status_code, 200)
        self.assertEqual(self.client.get(reverse("swagger-ui")).status_code, 200)

    @override_settings(CORS_ALLOWED_ORIGINS=["http://localhost:5173"])
    def test_cors_allows_only_configured_origins(self):
        allowed = self.client.get(reverse("schema"), HTTP_ORIGIN="http://localhost:5173")
        blocked = self.client.get(reverse("schema"), HTTP_ORIGIN="http://evil.example")
        self.assertEqual(allowed["Access-Control-Allow-Origin"], "http://localhost:5173")
        self.assertNotIn("Access-Control-Allow-Origin", blocked)
