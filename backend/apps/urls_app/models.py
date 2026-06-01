import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone


class ShortURL(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="short_urls",
        db_index=True,
    )
    original_url = models.URLField(max_length=2048)
    short_code = models.CharField(max_length=50, unique=True, db_index=True)
    is_custom_alias = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, db_index=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "short_urls"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["short_code"]),
            models.Index(fields=["user", "-created_at"]),
            models.Index(fields=["is_active", "expires_at"]),
        ]

    def __str__(self):
        return f"{self.short_code} → {self.original_url[:50]}"

    @property
    def is_expired(self):
        if self.expires_at is None:
            return False
        return timezone.now() > self.expires_at

    @property
    def is_accessible(self):
        return self.is_active and not self.is_expired

    @property
    def short_url(self):
        return f"{settings.BASE_URL}/{self.short_code}"
