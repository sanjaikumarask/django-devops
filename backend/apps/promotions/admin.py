from django.contrib import admin
from .models import Promotion

@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'banner_type', 'is_active', 'display_order')
    list_filter = ('banner_type', 'is_active')
    search_fields = ('title', 'subtitle')
    list_editable = ('is_active', 'display_order')
