from rest_framework import serializers
from django.db import transaction

from .models import Product, Category, ProductImage
from apps.inventory.models import Inventory
from apps.vendors.models import Vendor


# ============================
# CATEGORY
# ============================
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]
        read_only_fields = ["id"]


class ProductImageSerializer(serializers.ModelSerializer):
    url = serializers.ImageField(source="image")

    class Meta:
        model = ProductImage
        fields = ["url"]


# ============================
# PUBLIC PRODUCT (STORE FRONT)
# ============================
class PublicProductSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="name")
    originalPrice = serializers.DecimalField(source="original_price", max_digits=10, decimal_places=2)
    reviews = serializers.IntegerField(source="reviews_count")
    images = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    category_name = serializers.CharField(source="category.name", read_only=True)
    available_stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "sku",
            "title",
            "name",
            "slug",
            "brand",
            "description",
            "price",
            "originalPrice",
            "rating",
            "reviews",
            "image",
            "images",
            "available_stock",
            "category",
            "category_name",
            "details",
            "colors",
            "sizes",
        ]

    def get_available_stock(self, obj):
        """
        Aggregate stock across ALL vendors.

        IMPORTANT:
        - Uses prefetched inventories
        - No service call
        - Always reflects latest vendor stock
        """
        total = 0
        for inv in obj.inventories.all():
            total += max(
                inv.total_stock - inv.reserved_stock - inv.sold_stock,
                0
            )
        return total

    def get_image(self, obj):
        request = self.context.get("request")
        if not obj.image or not request:
            return None
        return request.build_absolute_uri(obj.image.url)

    def get_images(self, obj):
        request = self.context.get("request")
        if not request:
            return []
        urls = []
        if obj.image:
            urls.append(request.build_absolute_uri(obj.image.url))
        for img in obj.gallery.all():
            urls.append(request.build_absolute_uri(img.image.url))
        return urls


# ============================
# VENDOR PRODUCT LIST (DASHBOARD)
# ============================
class VendorProductListSerializer(serializers.ModelSerializer):
    available_stock = serializers.SerializerMethodField()
    total_stock = serializers.IntegerField(source="inventory.total_stock", read_only=True)
    reserved_stock = serializers.IntegerField(source="inventory.reserved_stock", read_only=True)
    sold_stock = serializers.IntegerField(source="inventory.sold_stock", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "sku",
            "name",
            "price",
            "is_active",
            "is_approved",
            "total_stock",
            "reserved_stock",
            "sold_stock",
            "available_stock",
            "created_at",
        ]

    def get_available_stock(self, obj):
        inv = getattr(obj, "inventory", None)
        if not inv:
            return 0
        return max(
            inv.total_stock - inv.reserved_stock - inv.sold_stock,
            0
        )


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
        request = self.context["request"]
        vendor = Vendor.objects.get(owner=request.user)

        product = Product.objects.create(
            vendor=vendor,
            is_approved=False,
            **validated_data,
        )

        # Ensure inventory row exists
        Inventory.objects.get_or_create(
            product=product,
            vendor=vendor,
            defaults={"total_stock": 0},
        )

        return product
