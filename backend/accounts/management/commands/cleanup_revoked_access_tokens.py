from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import RevokedAccessToken


class Command(BaseCommand):
    help = "Remove expired access-token revocation records."

    def handle(self, *args, **options):
        count, _ = RevokedAccessToken.objects.filter(expires_at__lte=timezone.now()).delete()
        self.stdout.write(f"Removed {count} expired access-token revocation records.")
