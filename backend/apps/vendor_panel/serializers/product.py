from rest_framework import serializers
from django.db import transaction
from django.db.models import Sum

from apps.products.models import Product, Category
from apps.inventory.models import Inventory


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]
        read_only_fields = fields


# ============================
# VENDOR PRODUCT LIST (READ)
# ============================
class VendorProductListSerializer(serializers.ModelSerializer):
    available_stock = serializers.SerializerMethodField()
    total_stock = serializers.SerializerMethodField()
    reserved_stock = serializers.SerializerMethodField()
    sold_stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "sku",
            "name",
            "description",
            "price",
            "is_active",
            "is_approved",
            "total_stock",
            "reserved_stock",
            "sold_stock",
            "available_stock",
            "created_at",
        ]

    def _get_totals(self, obj):
        cache_attr = "_vendor_inv_totals"
        if hasattr(obj, cache_attr):
            return getattr(obj, cache_attr)

        request = self.context.get("request")
        if not request or not hasattr(request.user, "vendor"):
            totals = {"total": 0, "reserved": 0, "sold": 0}
        else:
            agg = Inventory.objects.filter(
                product=obj, vendor=request.user.vendor
            ).aggregate(
                total=Sum("total_stock"),
                reserved=Sum("reserved_stock"),
                sold=Sum("sold_stock"),
            )
            totals = {
                "total": agg["total"] or 0,
                "reserved": agg["reserved"] or 0,
                "sold": agg["sold"] or 0,
            }

        setattr(obj, cache_attr, totals)
        return totals

    def get_total_stock(self, obj):
        return self._get_totals(obj)["total"]

    def get_reserved_stock(self, obj):
        return self._get_totals(obj)["reserved"]

    def get_sold_stock(self, obj):
        return self._get_totals(obj)["sold"]

    def get_available_stock(self, obj):
        t = self._get_totals(obj)
        return max(t["total"] - t["reserved"] - t["sold"], 0)


# ============================
# VENDOR PRODUCT WRITE
# ============================
class VendorProductWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "sku",
            "name",
            "description",
            "price",
            "image",
            "category",
            "is_active",
        ]

    @transaction.atomic
    def create(self, validated_data):
        """
        Vendor is injected from the VIEW via serializer.save(vendor=...)
        DO NOT re-assign vendor here.
        """
        product = Product.objects.create(
            is_approved=False,
            **validated_data,
        )

        Inventory.objects.get_or_create(
            product=product,
            vendor=product.vendor,
            defaults={"total_stock": 0},
        )

        return product
