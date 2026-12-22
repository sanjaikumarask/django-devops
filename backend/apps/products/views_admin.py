from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Product, Category
from .serializers import CategorySerializer
from apps.products.serializers_admin import AdminProductSerializer


# ============================
# ADMIN PRODUCTS
# ============================
class AdminProductViewSet(viewsets.ModelViewSet):
    queryset = (
        Product.objects
        .select_related("vendor", "category")
        .prefetch_related("inventories")  # ✅ correct
        .order_by("-created_at")
    )

    serializer_class = AdminProductSerializer
    permission_classes = [permissions.IsAdminUser]
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "sku", "vendor__name"]

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        product = self.get_object()
        product.is_approved = True
        product.save(update_fields=["is_approved"])
        return Response({"detail": "Product approved"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    def unapprove(self, request, pk=None):
        product = self.get_object()
        product.is_approved = False
        product.save(update_fields=["is_approved"])
        return Response({"detail": "Product unapproved"}, status=status.HTTP_200_OK)


# ============================
# ADMIN CATEGORIES  ✅ THIS WAS MISSING
# ============================
class AdminCategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]


# ============================
# PUBLIC CATEGORIES
# ============================
class PublicCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
