from django.conf import settings
from django.db import models


class Resume(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resumes'
    )

    original_filename = models.CharField(
        max_length=255
    )

    file = models.FileField(
        upload_to='resumes/%Y/%m/'
    )

    extracted_text = models.TextField(
        blank=True
    )

    parsed_data = models.JSONField(
        default=dict,
        blank=True
    )

    version = models.PositiveIntegerField(
        default=1
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.user.email} - Resume v{self.version}"