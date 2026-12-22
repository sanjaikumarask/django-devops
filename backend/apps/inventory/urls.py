from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import InventoryViewSet, InventoryLogViewSet
from .views_vendor import VendorInventoryUpdateAPI

router = DefaultRouter()
router.register("items", InventoryViewSet, basename="inventory-items")
router.register("logs", InventoryLogViewSet, basename="inventory-logs")

urlpatterns = [
    # 🔑 Vendor inventory update (PATCH total_stock)
    path(
        "vendor/products/<int:product_id>/inventory/",
        VendorInventoryUpdateAPI.as_view(),
        name="vendor-inventory-update",
    ),
]

# ✅ Append router URLs LAST
urlpatterns += router.urls
