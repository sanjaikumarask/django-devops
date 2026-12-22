from django.urls import path
from apps.vendor_panel.views.ready_to_ship import VendorReadyToShipAPI
from apps.vendor_panel.views.in_transit import VendorInTransitAPI
from apps.vendor_panel.views.completed import VendorCompletedOrdersAPI



from apps.vendor_panel.views.dashboard import VendorDashboardAPI
from apps.vendor_panel.views.orders import (
    VendorOrderListAPI,
    VendorOrderDetailAPI,
)
from apps.vendor_panel.views.products import (
    VendorProductListAPI,
    VendorProductDetailAPI,
)
from apps.vendor_panel.views.payouts import VendorPayoutSummaryAPI
from apps.vendor_panel.views.payout_history import VendorPayoutHistoryAPI
from apps.vendor_panel.views.payout_export import VendorPayoutCSVExportAPI


urlpatterns = [
    # ======================
    # DASHBOARD
    # ======================
    path(
        "dashboard/",
        VendorDashboardAPI.as_view(),
        name="vendor-dashboard",
    ),

    # ======================
    # PRODUCTS
    # ======================
    path(
        "products/",
        VendorProductListAPI.as_view(),
        name="vendor-products",
    ),
    path(
        "products/<int:pk>/",
        VendorProductDetailAPI.as_view(),
        name="vendor-product-detail",
    ),

    # ======================
    # ORDERS
    # ======================
    path(
        "orders/",
        VendorOrderListAPI.as_view(),
        name="vendor-orders",
    ),
    path(
        "orders/<int:pk>/",
        VendorOrderDetailAPI.as_view(),
        name="vendor-order-detail",
    ),

    # ======================
    # PAYOUTS
    # ======================
    path(
        "payout-summary/",
        VendorPayoutSummaryAPI.as_view(),
        name="vendor-payout-summary",
    ),
    path(
        "payout-history/export/",
        VendorPayoutCSVExportAPI.as_view(),
        name="vendor-payout-export",
    ),
    path(
        "payout-history/",
        VendorPayoutHistoryAPI.as_view(),
        name="vendor-payout-history",
    ),


        # ======================
    # SHIPPING QUEUES
    # ======================
    path(
        "orders/ready-to-ship/",
        VendorReadyToShipAPI.as_view(),
        name="vendor-ready-to-ship",
    ),
    path(
        "orders/in-transit/",
        VendorInTransitAPI.as_view(),
        name="vendor-in-transit",
    ),
    path(
        "orders/completed/",
        VendorCompletedOrdersAPI.as_view(),
        name="vendor-completed-orders",
    ),
]

