from rest_framework import generics, permissions

from apps.products.models import Product
from apps.vendor_panel.permissions import IsVendorUser
from apps.vendor_panel.serializers.product import (
    VendorProductListSerializer,
    VendorProductWriteSerializer,
)


class VendorProductListAPI(generics.ListCreateAPIView):
    """
    Vendor product listing + creation.
    Vendor can ONLY see and create their own products.
    """
    permission_classes = [permissions.IsAuthenticated, IsVendorUser]

    def get_queryset(self):
        return (
            Product.objects
            .filter(vendor=self.request.user.vendor)
            .select_related("category", "vendor")
            .prefetch_related("inventories")  # 🔴 REQUIRED
            .order_by("-created_at")
        )

    def get_serializer_class(self):
        if self.request.method == "POST":
            return VendorProductWriteSerializer
        return VendorProductListSerializer

    def perform_create(self, serializer):
        # 🔴 NON-NEGOTIABLE: never trust frontend
        serializer.save(vendor=self.request.user.vendor)

    def get_serializer_context(self):
        return {"request": self.request}


class VendorProductDetailAPI(generics.RetrieveUpdateAPIView):
    """
    Vendor product detail + partial update.
    DELETE intentionally disabled.
    """
    permission_classes = [permissions.IsAuthenticated, IsVendorUser]
    http_method_names = ["get", "patch"]

    def get_queryset(self):
        return (
            Product.objects
            .filter(vendor=self.request.user.vendor)
            .select_related("category", "vendor")
            .prefetch_related("inventories")  # 🔴 REQUIRED
        )

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return VendorProductWriteSerializer
        return VendorProductListSerializer

    def get_serializer_context(self):
        return {"request": self.request}
