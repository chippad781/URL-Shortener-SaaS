from django.db import models


class ClickEvent(models.Model):
    url = models.ForeignKey(
        "urls_app.ShortURL",
        on_delete=models.CASCADE,
        related_name="click_events",
        db_index=True,
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, default="")
    country = models.CharField(max_length=100, blank=True, default="")
    browser = models.CharField(max_length=100, blank=True, default="")
    device_type = models.CharField(max_length=50, blank=True, default="")  # mobile/tablet/desktop
    clicked_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "click_events"
        ordering = ["-clicked_at"]
        indexes = [
            models.Index(fields=["url", "-clicked_at"]),
            models.Index(fields=["clicked_at"]),
        ]

    def __str__(self):
        return f"Click on {self.url.short_code} at {self.clicked_at}"
