from django.contrib import admin
from .models import Vendor


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "owner",
        "is_approved",
        "is_active",
        "created_at",
    )
    list_filter = ("is_approved", "is_active")
    search_fields = ("name", "owner__email")
