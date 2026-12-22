from django.urls import path, include
from rest_framework.routers import DefaultRouter

from apps.adminpanel_api.views_auth import AdminLoginAPI
from apps.adminpanel_api.views.core import (
    AdminMeAPI,
    AdminDashboardAPI,
    AdminSystemStatsAPI,
    AdminCustomerViewSet,
    AdminOrderListAPI,
    AdminOrderDetailAPI,
    AdminProductListAPI,
    AdminApproveProductAPI,
    AdminVendorListAPI,
    AdminApproveVendorAPI,
    AdminRejectVendorAPI,
)
from apps.adminpanel_api.views.shipping import (
    AdminReadyToShipAPI,
    AdminInTransitAPI,
    AdminDeliveredAPI,
    AdminCreateShipmentAPI,
)
from apps.adminpanel_api.views.marketing import (
    AdminPromotionViewSet,
    AdminCouponViewSet,
)

app_name = "adminpanel"

router = DefaultRouter()
router.register(
    "customers",
    AdminCustomerViewSet,
    basename="admin-customers",
)
router.register(
    "promotions",
    AdminPromotionViewSet,
    basename="admin-promotions",
)
router.register(
    "coupons",
    AdminCouponViewSet,
    basename="admin-coupons"
)

from apps.adminpanel_api.views.financials import (
    AdminInvoiceViewSet,
    AdminPaymentViewSet,
    AdminRefundViewSet,
)

router.register(
    "invoices",
    AdminInvoiceViewSet,
    basename="admin-invoices",
)
router.register(
    "payments",
    AdminPaymentViewSet,
    basename="admin-payments",
)
router.register(
    "refunds",
    AdminRefundViewSet,
    basename="admin-refunds",
)

urlpatterns = [
    # =========================
    # AUTH / ME
    # =========================
    path("me/", AdminMeAPI.as_view(), name="admin-me"),
    path("auth/login/", AdminLoginAPI.as_view(), name="admin-login"),

    # =========================
    # DASHBOARD / STATS
    # =========================
    path("dashboard/", AdminDashboardAPI.as_view(), name="admin-dashboard"),
    path("system-stats/", AdminSystemStatsAPI.as_view(), name="admin-system-stats"),

    # =========================
    # ORDERS
    # =========================
    path("orders/", AdminOrderListAPI.as_view(), name="admin-orders"),
    path(
        "orders/<int:pk>/",
        AdminOrderDetailAPI.as_view(),
        name="admin-order-detail",
    ),

    # =========================
    # PRODUCTS (list/CRUD handled by apps.products.urls AdminProductViewSet)
    # =========================
    path(
        "products/<int:product_id>/approve/",
        AdminApproveProductAPI.as_view(),
        name="admin-approve-product",
    ),

    # =========================
    # VENDORS
    # =========================
    path("vendors/", AdminVendorListAPI.as_view(), name="admin-vendors"),
    path(
        "vendors/<int:vendor_id>/approve/",
        AdminApproveVendorAPI.as_view(),
        name="admin-approve-vendor",
    ),
    path(
        "vendors/<int:vendor_id>/reject/",
        AdminRejectVendorAPI.as_view(),
        name="admin-reject-vendor",
    ),

    # =========================
    # SHIPPING
    # =========================
    path(
        "shipping/ready-to-ship/",
        AdminReadyToShipAPI.as_view(),
        name="admin-ready-ship",
    ),
    path(
        "shipping/in-transit/",
        AdminInTransitAPI.as_view(),
        name="admin-in-transit",
    ),
    path(
        "shipping/delivered/",
        AdminDeliveredAPI.as_view(),
        name="admin-delivered",
    ),
    path(
        "shipping/create/<int:vendor_order_id>/",
        AdminCreateShipmentAPI.as_view(),
        name="admin-create-shipment",
    ),

    # =========================
    # ROUTER
    # =========================
    path("", include(router.urls)),
]
