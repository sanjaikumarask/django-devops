from django.urls import path
from apps.shipping.views_admin import (
    AdminCreateShipmentAPI,
    AdminShipShipmentAPI,
)

urlpatterns = [
    path(
        "vendor-orders/<int:vendor_order_id>/create-shipment/",
        AdminCreateShipmentAPI.as_view(),
        name="admin-create-shipment",   # ✅
    ),
    path(
        "shipments/<int:shipment_id>/ship/",
        AdminShipShipmentAPI.as_view(),
        name="admin-ship-shipment",     # ✅
    ),
]

