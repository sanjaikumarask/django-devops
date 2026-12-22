from rest_framework import serializers
from apps.ledger.models import VendorLedger


class VendorLedgerSerializer(serializers.ModelSerializer):
    vendor_order_id = serializers.IntegerField(
        source="vendor_order.id", read_only=True
    )

    class Meta:
        model = VendorLedger
        fields = [
            "id",
            "vendor_order_id",
            "gross_amount",
            "commission_amount",
            "net_amount",
            "status",
            "created_at",
        ]
