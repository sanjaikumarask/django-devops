from django.urls import path
from apps.shipping.views import ship_vendor_order
from apps.shipping.webhook import shiprocket_webhook

urlpatterns = [
    # 👮 ADMIN — request shipping for a vendor order
    path(
        "admin/vendor-orders/<int:vendor_order_id>/ship/",
        ship_vendor_order,
        name="admin-ship-vendor-order",
    ),

    # 📡 SYSTEM — Shiprocket webhook (NO AUTH)
    path(
        "system/webhooks/shiprocket/v1/",
        shiprocket_webhook,
        name="shiprocket-webhook",
    ),
]
