from django.contrib import admin
from .models import Payment, Refund, SettlementBatch, VendorPayout

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'gateway', 'amount', 'status', 'created_at')
    list_filter = ('status', 'gateway', 'created_at')
    search_fields = ('gateway_order_id', 'gateway_payment_id', 'payer_email', 'order__id')
    readonly_fields = ('raw_payload',)

@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = ('id', 'payment', 'amount', 'reason', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('gateway_refund_id', 'payment__gateway_payment_id')
    readonly_fields = ('raw_payload',)

@admin.register(SettlementBatch)
class SettlementBatchAdmin(admin.ModelAdmin):
    list_display = ('id', 'period_start', 'period_end', 'status', 'total_amount', 'created_at')
    list_filter = ('status', 'created_at')

@admin.register(VendorPayout)
class VendorPayoutAdmin(admin.ModelAdmin):
    list_display = ('id', 'vendor', 'order', 'status', 'net_amount', 'created_at')
    list_filter = ('status', 'vendor')
    search_fields = ('vendor__store_name', 'order__id')
