# apps/orders/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .api import OrderViewSet
from .api_guest import GuestOrderViewSet
from .api_create import CreateOrderAPI
from .api_me import OrderMeAPI
from .api_customers import CustomerOrdersAPI
from .api_analytics import AdminMetricsView
from .views import OrderTrackingAPI, UserOrderDetailAPI
from .api_vendor import (
    VendorOrderListAPI,
    VendorOrderStatusUpdateAPI,
)

router = DefaultRouter()
router.register(
    r"admin/orders",
    OrderViewSet,
    basename="admin-orders",
)

urlpatterns = [
    # ==============================
    # 🛒 CHECKOUT
    # ==============================
    path("create/", CreateOrderAPI.as_view()),

    # ==============================
    # 👤 GUEST
    # ==============================
    path("guest/", GuestOrderViewSet.as_view({"get": "list"})),
    path("guest/<int:pk>/", GuestOrderViewSet.as_view({"get": "retrieve"})),

    # ==============================
    # 📦 TRACKING
    # ==============================
    path("<int:order_id>/tracking/", OrderTrackingAPI.as_view()),

    # ==============================
    # 👤 USER
    # ==============================
    path("<int:pk>/detail/", UserOrderDetailAPI.as_view()),
    path("me/", OrderMeAPI.as_view()),
    path("history/", OrderMeAPI.as_view(), name="order-history"),

    # ==============================
    # 👥 CUSTOMER (ADMIN)
    # ==============================
    path(
        "customer/<int:customer_id>/",
        CustomerOrdersAPI.as_view(),
    ),

    # ==============================
    # 👮 ADMIN
    # ==============================
    path("admin/metrics/", AdminMetricsView.as_view()),
    path("", include(router.urls)),

    # ==============================
    # 🧾 VENDOR
    # ==============================
    path("vendor/orders/", VendorOrderListAPI.as_view()),
    path(
        "vendor/orders/<int:order_id>/status/",
        VendorOrderStatusUpdateAPI.as_view(),
    ),
]
