# apps/shipping/admin.py

from django.contrib import admin
from .models import Shipment, ShipmentEvent


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "vendor_order_id",
        "order_id",
        "status",
        "awb_code",
        "courier_name",
        "provider",
        "shiprocket_shipment_id",
        "created_at",
    )

    list_select_related = (
        "vendor_order",
        "vendor_order__order",
    )

    readonly_fields = (
        "id",
        "vendor_order",
        "order_id",
        "shiprocket_order_id",
        "shiprocket_shipment_id",
        "awb_code",
        "created_at",
        "updated_at",
    )

    search_fields = (
        "awb_code",
        "shiprocket_order_id",
        "shiprocket_shipment_id",
        "vendor_order__order__id",
    )

    list_filter = (
        "status",
        "provider",
        "courier_name",
    )

    ordering = ("-created_at",)

    # ---------- Derived fields (admin-only helpers) ----------

    @admin.display(description="Vendor Order ID")
    def vendor_order_id(self, obj):
        return obj.vendor_order_id

    @admin.display(description="Order ID")
    def order_id(self, obj):
        return obj.vendor_order.order_id


@admin.register(ShipmentEvent)
class ShipmentEventAdmin(admin.ModelAdmin):
    list_display = (
        "shipment",
        "event_code",
        "event_time",
        "created_at",
    )

    list_select_related = ("shipment",)

    search_fields = (
        "shipment__awb_code",
        "event_code",
    )

    ordering = ("-event_time",)
