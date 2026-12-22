# apps/ledger/serializers_admin.py

from rest_framework import serializers
from apps.ledger.models import VendorLedger


class AdminVendorLedgerSerializer(serializers.ModelSerializer):
    vendor_name = serializers.CharField(
        source="vendor.name",
        read_only=True,
    )
    order_id = serializers.IntegerField(
        source="vendor_order.order.id",
        read_only=True,
    )

    class Meta:
        model = VendorLedger
        fields = [
            "id",
            "vendor_name",
            "order_id",
            "gross_amount",
            "commission_amount",
            "net_amount",
            "status",
            "created_at",
        ]
