from rest_framework import serializers
from apps.shipping.models import Shipment, ShipmentEvent


# ==========================================
# SHIPMENT EVENT (READ-ONLY, IMMUTABLE)
# ==========================================
class ShipmentEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShipmentEvent
        fields = [
            "event_code",
            "event_message",
            "event_time",
        ]
        read_only_fields = fields


# ==========================================
# SHIPMENT (ADMIN / VENDOR READ)
# ==========================================
class ShipmentSerializer(serializers.ModelSerializer):
    events = serializers.SerializerMethodField()
    vendor_order_id = serializers.SerializerMethodField()
    order_id = serializers.SerializerMethodField()
    tracking_url = serializers.SerializerMethodField()

    class Meta:
        model = Shipment
        fields = [
            "id",
            "order_id",
            "vendor_order_id",
            "status",
            "awb_code",
            "courier_name",
            "tracking_url",
            "events",
        ]
        read_only_fields = fields

    # -----------------------------
    # SAFE RELATION ACCESSORS
    # -----------------------------
    def get_vendor_order_id(self, obj):
        return obj.vendor_order_id if obj.vendor_order_id else None

    def get_order_id(self, obj):
        """
        Safe traversal:
        Shipment → VendorOrder → Order
        """
        if obj.vendor_order and obj.vendor_order.order_id:
            return obj.vendor_order.order_id
        return None

    # -----------------------------
    # EVENTS (IMMUTABLE LOG)
    # -----------------------------
    def get_events(self, obj):
        qs = obj.events.all().order_by("-event_time")
        return ShipmentEventSerializer(qs, many=True).data

    # -----------------------------
    # TRACKING URL (FALLBACK LOGIC)
    # -----------------------------
    def get_tracking_url(self, obj):
        """
        Priority:
        1️⃣ Provider-supplied tracking URL
        2️⃣ Shiprocket fallback using AWB
        """
        if obj.tracking_url:
            return obj.tracking_url

        if obj.awb_code:
            return f"https://shiprocket.co/tracking/{obj.awb_code}"

        return None
