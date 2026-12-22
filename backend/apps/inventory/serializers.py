from rest_framework import serializers
from .models import Inventory, InventoryLog


class InventorySerializer(serializers.ModelSerializer):
    sku = serializers.CharField(source="product.sku", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    available_stock = serializers.SerializerMethodField()

    class Meta:
        model = Inventory
        fields = [
            "id",
            "sku",
            "product_name",
            "total_stock",
            "reserved_stock",
            "sold_stock",
            "available_stock",
            "updated_at",
        ]
        read_only_fields = [
            "reserved_stock",
            "sold_stock",
            "available_stock",
            "updated_at",
        ]

    def get_available_stock(self, obj):
        return obj.available_stock


class InventoryLogSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(
        source="inventory.product.sku",
        read_only=True,
    )
    product_name = serializers.CharField(
        source="inventory.product.name",
        read_only=True,
    )

    class Meta:
        model = InventoryLog
        fields = [
            "id",
            "sku",
            "product_name",
            "change",
            "reason",
            "reference_type",
            "reference_id",
            "created_at",
        ]
