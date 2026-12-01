import os

os.environ.setdefault("DJANGO_SECRET_KEY", "test-only-key-not-for-deployment-at-least-32-bytes")
os.environ["DATABASE_ENGINE"] = "sqlite"

from .settings import *  # noqa: F403

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
