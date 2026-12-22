from django.contrib import admin
from .models import Coupon

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        'code', 'discount_type', 'value', 
        'min_purchase_amount', 'active', 'start_date', 'end_date'
    )
    list_filter = ('discount_type', 'active', 'start_date', 'end_date')
    search_fields = ('code', 'discount_type')
    readonly_fields = ('used_count',)
