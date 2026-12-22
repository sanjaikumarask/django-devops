from rest_framework import serializers
from apps.orders.models.vendor_order import VendorOrder


class VendorOrderSerializer(serializers.ModelSerializer):
    allowed_transitions = serializers.SerializerMethodField()

    class Meta:
        model = VendorOrder
        fields = [
            "id",
            "status",
            "allowed_transitions",
            "subtotal",
            "commission",
            "vendor_earning",
            "is_paid",
            "created_at",
        ]

    def get_allowed_transitions(self, obj):
        return list(obj.ALLOWED_TRANSITIONS.get(obj.status, []))
