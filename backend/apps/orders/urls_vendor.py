from django.urls import path
from apps.orders.api_vendor import (
    VendorOrderListAPI,
    VendorOrderStatusUpdateAPI,
)

urlpatterns = [
    path(
        "orders/",
        VendorOrderListAPI.as_view(),
        name="vendor-orders-list",
    ),
    path(
        "orders/<int:order_id>/status/",
        VendorOrderStatusUpdateAPI.as_view(),
        name="vendor-order-status",
    ),
]
