from django.contrib import admin
from .models import SocialProfile

@admin.register(SocialProfile)
class SocialProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "provider", "uid", "created_at")
    list_filter = ("provider",)
    search_fields = ("user__email", "uid")
