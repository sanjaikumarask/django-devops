# apps/products/serializers_admin.py

from rest_framework import serializers
from apps.products.models import Product
from apps.inventory.models import Inventory


class AdminProductSerializer(serializers.ModelSerializer):
    vendor_name = serializers.CharField(source="vendor.name", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    image_url = serializers.SerializerMethodField()
    stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "sku",
            "description",
            "price",
            "category",
            "category_name",
            "image",
            "image_url",
            "is_active",
            "is_approved",
            "vendor",
            "vendor_name",
            "stock",
            "created_at",
        ]
        extra_kwargs = {
            "vendor": {"required": False, "allow_null": True},
        }

    def get_stock(self, obj):
        inventory = Inventory.objects.filter(product=obj).first()
        return inventory.available_stock if inventory else 0

    def get_image_url(self, obj):
        request = self.context.get("request")
        if not obj.image:
            return None
        return request.build_absolute_uri(obj.image.url) if request else obj.image.url
