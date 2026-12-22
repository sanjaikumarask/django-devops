from rest_framework import serializers
from apps.orders.models import VendorOrder


class VendorOrderStatusSerializer(serializers.ModelSerializer):
    """
    Vendor-controlled status transitions.
    Vendors can ONLY:
    PLACED   → ACCEPTED
    ACCEPTED → PACKED
    """

    class Meta:
        model = VendorOrder
        fields = ["status"]

    def validate_status(self, value):
        vendor_order = self.instance
        current = vendor_order.status

        # -------------------------------------------------
        # NO-OP
        # -------------------------------------------------
        if value == current:
            raise serializers.ValidationError(
                "Order is already in this status"
            )

        # -------------------------------------------------
        # TERMINAL STATES (HARD STOP)
        # -------------------------------------------------
        if current in {
            VendorOrder.STATUS_CANCELLED,
            VendorOrder.STATUS_DELIVERED,
        }:
            raise serializers.ValidationError(
                "Terminal orders cannot be updated"
            )

        # -------------------------------------------------
        # VENDOR-ALLOWED TRANSITIONS ONLY
        # -------------------------------------------------
        allowed_transitions = {
            VendorOrder.STATUS_PLACED: {VendorOrder.STATUS_ACCEPTED},
            VendorOrder.STATUS_ACCEPTED: {VendorOrder.STATUS_PACKED},
        }

        allowed = allowed_transitions.get(current, set())

        if value not in allowed:
            raise serializers.ValidationError(
                f"Invalid vendor transition: {current} → {value}"
            )

        # -------------------------------------------------
        # SHIPPING SAFETY GUARD
        # -------------------------------------------------
        if (
            value == VendorOrder.STATUS_PACKED
            and hasattr(vendor_order, "shipment")
        ):
            raise serializers.ValidationError(
                "Shipment already exists for this order"
            )

        return value
