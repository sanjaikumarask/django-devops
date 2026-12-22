from rest_framework import serializers
from apps.orders.models import VendorOrder, OrderItem
from apps.shipping.models import Shipment, ShipmentEvent


# =====================================================
# ORDER ITEM (VENDOR VIEW — SNAPSHOT SAFE)
# =====================================================
class VendorOrderItemReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            "id",
            "name",
            "sku",
            "price",
            "qty",
            "status",
        ]
        read_only_fields = fields


# =====================================================
# SHIPMENT EVENT (READ ONLY)
# =====================================================
class ShipmentEventReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShipmentEvent
        fields = [
            "event_code",
            "event_message",
            "event_time",
        ]
        read_only_fields = fields


# =====================================================
# SHIPMENT (VENDOR SAFE VIEW)
# =====================================================
class ShipmentReadSerializer(serializers.ModelSerializer):
    vendor_status = serializers.SerializerMethodField()
    events = serializers.SerializerMethodField()

    class Meta:
        model = Shipment
        fields = [
            "id",
            "vendor_status",
            "awb_code",
            "courier_name",
            "tracking_url",
            "events",
        ]
        read_only_fields = fields

    def get_vendor_status(self, obj):
        mapping = {
            "CREATED": "READY",
            "REQUESTED": "READY",
            "SHIPPED": "IN_TRANSIT",
            "DELIVERED": "DELIVERED",
            "RTO": "RTO",
            "CANCELLED": "CANCELLED",
            "FAILED": "ISSUE",
        }
        return mapping.get(obj.status, "UNKNOWN")

    def get_events(self, obj):
        qs = obj.events.all().order_by("-event_time")
        return ShipmentEventReadSerializer(qs, many=True).data


# =====================================================
# VENDOR ORDER (UNIT OF WORK — SOURCE OF TRUTH)
# =====================================================
class VendorOrderReadSerializer(serializers.ModelSerializer):
    order_id = serializers.IntegerField(
        source="order.id",
        read_only=True,
    )

    items = VendorOrderItemReadSerializer(
        many=True,
        read_only=True,
    )

    shipment = ShipmentReadSerializer(read_only=True)

    class Meta:
        model = VendorOrder
        fields = [
            "id",
            "order_id",
            "status",
            "vendor_earning",
            "created_at",
            "items",
            "shipment",
        ]
        read_only_fields = fields
