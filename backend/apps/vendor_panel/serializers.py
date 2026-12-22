from rest_framework import serializers
from django.db.models import Sum, F, ExpressionWrapper, IntegerField

from apps.orders.models import OrderItem
from apps.products.models import Product
from apps.inventory.models import Inventory


class VendorOrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="product.name",
        read_only=True,
    )

    order_id = serializers.IntegerField(
        source="vendor_order.order_id",
        read_only=True,
    )

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "order_id",
            "product_name",
            "qty",
            "price",
            "status",
            "created_at",
        ]


class VendorProductSerializer(serializers.ModelSerializer):
    stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "price",
            "is_active",
            "stock",
            "created_at",
        ]
        read_only_fields = ["stock"]

    def get_stock(self, obj):
        """
        Correct stock calculation for 1-to-many inventory
        """
        return (
            Inventory.objects
            .filter(product=obj)
            .aggregate(
                available=Sum(
                    ExpressionWrapper(
                        F("total_stock")
                        - F("reserved_stock")
                        - F("sold_stock"),
                        output_field=IntegerField(),
                    )
                )
            )["available"]
            or 0
        )
