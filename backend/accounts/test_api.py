from io import BytesIO, StringIO
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import override_settings
from django.utils import timezone
from PIL import Image
from rest_framework.test import APITestCase

from profiles.models import CandidateProfile
from accounts.models import RevokedAccessToken

User = get_user_model()
PASSWORD = "Genuine-strong-passphrase-746!"


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", FRONTEND_PASSWORD_RESET_URL="https://frontend.example/reset")
class AccountProfileAPITests(APITestCase):
    def register(self, email="person@example.com"):
        return self.client.post("/api/auth/register/", {"email": email, "password": PASSWORD}, format="json")

    def login(self, email="person@example.com", password=PASSWORD):
        return self.client.post("/api/auth/login/", {"email": email, "password": password}, format="json")

    def auth(self, access):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

    def test_registration_uniqueness_password_validation_and_no_password_leak(self):
        response = self.register("Person@Example.com")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["data"]["email"], "person@example.com")
        self.assertNotIn("password", response.data["data"])
        user = User.objects.get(email="person@example.com")
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.check_password(PASSWORD))
        self.assertTrue(CandidateProfile.objects.filter(user=user, experience_level="fresher", skills=[], projects=[]).exists())
        self.assertEqual(self.register("PERSON@example.com").status_code, 400)
        self.assertEqual(self.client.post("/api/auth/register/", {"email": "other@example.com", "password": "123"}, format="json").status_code, 400)
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create(email="PERSON@EXAMPLE.COM")

    def test_login_refresh_rotation_and_logout(self):
        self.register()
        self.assertEqual(self.login(password="wrong").status_code, 401)
        login = self.login("PERSON@example.com")
        self.assertEqual(login.status_code, 200)
        original = login.data["data"]
        self.auth(original["access"])
        self.assertEqual(self.client.get("/api/auth/me/").data["data"]["email"], "person@example.com")
        refresh = self.client.post("/api/auth/token/refresh/", {"refresh": original["refresh"]}, format="json")
        self.assertEqual(refresh.status_code, 200)
        tokens = refresh.data["data"]
        self.assertNotEqual(tokens["refresh"], original["refresh"])
        self.assertEqual(self.client.post("/api/auth/token/refresh/", {"refresh": original["refresh"]}, format="json").status_code, 401)
        self.auth(tokens["access"])
        self.assertEqual(self.client.post("/api/auth/logout/", {"refresh": tokens["refresh"]}, format="json").status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
        self.assertEqual(self.client.post("/api/auth/token/refresh/", {"refresh": tokens["refresh"]}, format="json").status_code, 401)
        self.assertEqual(self.client.post("/api/auth/token/refresh/", {"refresh": "not-a-token"}, format="json").status_code, 401)

    def test_logout_cannot_revoke_another_users_refresh(self):
        self.register()
        token_a = self.login().data["data"]
        self.register("other@example.com")
        token_b = self.login("other@example.com").data["data"]
        self.auth(token_a["access"])
        self.assertEqual(self.client.post("/api/auth/logout/", {"refresh": token_b["refresh"]}, format="json").status_code, 401)
        self.assertEqual(self.client.post("/api/auth/token/refresh/", {"refresh": token_b["refresh"]}, format="json").status_code, 200)

    def test_login_supports_preexisting_mixed_case_email(self):
        self.register()
        User.objects.filter(email="person@example.com").update(email="Person@Example.com")
        self.assertEqual(self.login("PERSON@example.com").status_code, 200)

    def test_password_reset_generic_response_one_time_token_and_old_tokens_invalidated(self):
        self.register()
        old = self.login().data["data"]
        known = self.client.post("/api/auth/password-reset/", {"email": "person@example.com"}, format="json")
        unknown = self.client.post("/api/auth/password-reset/", {"email": "missing@example.com"}, format="json")
        self.assertEqual(known.data, unknown.data)
        self.assertEqual(len(mail.outbox), 1)
        link = mail.outbox[0].body.splitlines()[1]
        params = parse_qs(urlsplit(link).query)
        data = {"uid": params["uid"][0], "token": params["token"][0], "new_password": "Another-strong-passphrase-948!"}
        self.assertEqual(self.client.post("/api/auth/password-reset/confirm/", {**data, "new_password": "123"}, format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/auth/password-reset/confirm/", data, format="json").status_code, 200)
        self.assertEqual(self.client.post("/api/auth/password-reset/confirm/", data, format="json").status_code, 400)
        self.auth(old["access"])
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
        self.assertEqual(self.client.post("/api/auth/token/refresh/", {"refresh": old["refresh"]}, format="json").status_code, 401)
        self.assertEqual(self.login(password=data["new_password"]).status_code, 200)

    def test_profile_is_private_validated_and_supports_freshers(self):
        self.assertEqual(self.client.get("/api/profiles/me/").status_code, 401)
        self.register()
        first = self.login().data["data"]
        self.auth(first["access"])
        profile = self.client.get("/api/profiles/me/").data["data"]
        self.assertEqual(profile["experience_level"], "fresher")
        self.assertEqual(profile["projects"], [])
        self.assertIsNone(profile["profile_image"])
        update = {"bio": "Candidate", "skills": ["Python"], "projects": [], "experience_level": "fresher", "graduation_year": 2028}
        self.assertEqual(self.client.patch("/api/profiles/me/", update, format="json").status_code, 200)
        self.assertEqual(self.client.patch("/api/profiles/me/", {"skills": "Python", "experience_level": "expert"}, format="json").status_code, 400)
        self.register("other@example.com")
        self.auth(self.login("other@example.com").data["data"]["access"])
        other = self.client.get("/api/profiles/me/").data["data"]
        self.assertNotEqual(other["id"], profile["id"])
        self.assertEqual(other["bio"], "")
        self.client.patch("/api/profiles/me/", {"user": profile["user"], "bio": "Other"}, format="json")
        self.auth(first["access"])
        self.assertEqual(self.client.get("/api/profiles/me/").data["data"]["bio"], "Candidate")

    def test_image_upload_and_authenticated_retrieval(self):
        self.register()
        token = self.login().data["data"]["access"]
        self.auth(token)
        with TemporaryDirectory() as media_dir, override_settings(MEDIA_ROOT=media_dir):
            image = BytesIO()
            Image.new("RGB", (2, 2), "red").save(image, "PNG")
            upload = SimpleUploadedFile("avatar.png", image.getvalue(), content_type="image/png")
            response = self.client.patch("/api/profiles/me/", {"profile_image": upload}, format="multipart")
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.data["data"]["profile_image"].endswith("/api/profiles/me/image/"))
            response = self.client.get("/api/profiles/me/image/")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response["Content-Type"], "image/png")
            self.assertTrue(b"".join(response.streaming_content).startswith(b"\x89PNG"))
            self.register("second@example.com")
            self.auth(self.login("second@example.com").data["data"]["access"])
            self.assertEqual(self.client.get("/api/profiles/me/image/").status_code, 404)
            self.auth(token)
            image_path = Path(CandidateProfile.objects.get(user__email="person@example.com").profile_image.path)
            with self.captureOnCommitCallbacks(execute=True):
                self.assertEqual(self.client.patch("/api/profiles/me/", {"profile_image": None}, format="json").status_code, 200)
            self.assertFalse(image_path.exists())
            invalid = SimpleUploadedFile("not-an-image.png", b"not an image", content_type="image/png")
            self.assertEqual(self.client.patch("/api/profiles/me/", {"profile_image": invalid}, format="multipart").status_code, 400)
            self.client.credentials()
            self.assertEqual(self.client.get("/api/profiles/me/image/").status_code, 401)

    def test_expired_revocations_can_be_cleaned(self):
        RevokedAccessToken.objects.create(jti="expired", expires_at=timezone.now() - timedelta(seconds=1))
        RevokedAccessToken.objects.create(jti="valid", expires_at=timezone.now() + timedelta(minutes=1))
        call_command("cleanup_revoked_access_tokens", stdout=StringIO())
        self.assertEqual(list(RevokedAccessToken.objects.values_list("jti", flat=True)), ["valid"])
