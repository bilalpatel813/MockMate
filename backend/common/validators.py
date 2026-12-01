from django.core.exceptions import ValidationError

from .constants import DEFAULT_MAX_UPLOAD_BYTES


def validate_upload_size(file):
    if file.size > DEFAULT_MAX_UPLOAD_BYTES:
        raise ValidationError("File exceeds the maximum size of 5 MiB.", code="file_too_large")
