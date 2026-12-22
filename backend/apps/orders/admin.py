from django.contrib import admin
from .models import Order, OrderItem, VendorOrder

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'sku', 'name', 'price', 'qty', 'status')
    can_delete = False

class VendorOrderInline(admin.TabularInline):
    model = VendorOrder
    extra = 0
    readonly_fields = ('vendor', 'subtotal', 'commission', 'vendor_earning')
    can_delete = False

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "order_status",
        "payment_status",
        "total_amount",
        "created_at",
    )

    list_filter = (
        "order_status",
        "payment_status",
        "created_at",
    )

    search_fields = (
        "id",
        "guest_id",
        "user__email",
        "user__username",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )

    inlines = [VendorOrderInline, OrderItemInline]

@admin.register(VendorOrder)
class VendorOrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'vendor', 'subtotal', 'vendor_earning')
    list_filter = ('vendor',)
    search_fields = ('order__id', 'vendor__store_name')

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product', 'name', 'price', 'qty', 'status')
    list_filter = ('status',)
    search_fields = ('order__id', 'name', 'sku')