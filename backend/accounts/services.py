import logging
from datetime import datetime, timezone
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth import get_user_model, password_validation
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.mail import send_mail
from django.db import transaction
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from .models import RevokedAccessToken

logger = logging.getLogger(__name__)
User = get_user_model()


def logout(user, access_token, refresh_string):
    with transaction.atomic():
        refresh = RefreshToken(refresh_string)
        OutstandingToken.objects.select_for_update().get(jti=refresh["jti"])
        # Recheck blacklist status after acquiring the lock.
        refresh = RefreshToken(refresh_string)
        if str(refresh.get("user_id")) != str(user.pk):
            raise AuthenticationFailed("Token does not belong to the current user.")
        refresh.blacklist()
        RevokedAccessToken.objects.get_or_create(
            jti=access_token["jti"],
            defaults={"expires_at": datetime.fromtimestamp(access_token["exp"], tz=timezone.utc)},
        )


def request_password_reset(email):
    user = User.objects.filter(email__iexact=email.strip(), is_active=True).first()
    if not user or not user.has_usable_password():
        return
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    if settings.FRONTEND_PASSWORD_RESET_URL:
        separator = "&" if "?" in settings.FRONTEND_PASSWORD_RESET_URL else "?"
        reset_link = settings.FRONTEND_PASSWORD_RESET_URL + separator + urlencode({"uid": uid, "token": token})
        body = f"Use this link to reset your MockMate password:\n{reset_link}\n"
    else:
        # Without a configured frontend, delivery is not useful and should be visible to operators.
        logger.error("Password reset email not sent: FRONTEND_PASSWORD_RESET_URL is not configured")
        return
    try:
        send_mail("Reset your MockMate password", body, settings.DEFAULT_FROM_EMAIL, [user.email])
    except Exception:
        # Preserve the same outward response for existing and non-existing accounts.
        logger.exception("Password reset email delivery failed")


@transaction.atomic
def confirm_password_reset(uid, token, new_password):
    try:
        user_id = force_str(urlsafe_base64_decode(uid))
        user = User.objects.select_for_update().get(pk=user_id, is_active=True)
    except (TypeError, ValueError, OverflowError, UnicodeDecodeError, DjangoValidationError, User.DoesNotExist):
        raise serializers.ValidationError({"token": ["Invalid or expired reset link."]})
    if not default_token_generator.check_token(user, token):
        raise serializers.ValidationError({"token": ["Invalid or expired reset link."]})
    try:
        password_validation.validate_password(new_password, user)
    except DjangoValidationError as exc:
        raise serializers.ValidationError({"new_password": exc.messages}) from exc
    user.set_password(new_password)
    user.save(update_fields=["password"])
