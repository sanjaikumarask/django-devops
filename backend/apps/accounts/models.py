from django.db import models
from django.conf import settings


class SocialProfile(models.Model):
    PROVIDER_CHOICES = (
        ("google", "Google"),
        ("facebook", "Facebook"),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="social_profile"
    )

    provider = models.CharField(max_length=20, choices=PROVIDER_CHOICES)
    uid = models.CharField(max_length=255)
    extra_data = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            # 🚨 CRITICAL: ensures (provider, uid) pairs are unique across all users
            models.UniqueConstraint(
                fields=["provider", "uid"],
                name="unique_provider_uid"
            )
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} - {self.provider}"


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    phone = models.CharField(max_length=20, blank=True, null=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

    def __str__(self):
        return f"Profile for {self.user.email}"
