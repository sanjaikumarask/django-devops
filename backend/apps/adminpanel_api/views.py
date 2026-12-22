from django.db.models import Sum, Count, Max
from django.utils.timezone import now, timedelta
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework import viewsets, filters, generics

from django.contrib.auth import get_user_model

from apps.orders.models import Order
from apps.products.models import Product
from apps.vendors.models import Vendor
from apps.shipping.models import Shipment

from apps.adminpanel_api.serializers import (
    AdminCustomerSerializer,
    AdminOrderListSerializer,
    AdminOrderDetailSerializer,
    AdminProductSerializer,   # 🔥 IMPORTED
)

User = get_user_model()


# =========================
# ADMIN: ME
# =========================
class AdminMeAPI(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        u = request.user
        return Response({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "name": u.get_full_name() or u.username,
            "is_staff": u.is_staff,
            "is_superuser": u.is_superuser,
        })


# =========================
# ADMIN: DASHBOARD
# =========================
class AdminDashboardAPI(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        today = now().date()

        paid_orders = Order.objects.filter(
            payment_status=Order.PAYMENT_PAID
        )

        today_revenue = (
            paid_orders
            .filter(created_at__date=today)
            .aggregate(total=Sum("total_amount"))["total"]
            or 0
        )

        return Response({
            "today_revenue": float(today_revenue),
            "total_orders": Order.objects.count(),
            "paid_orders": paid_orders.count(),
            "shipped_orders": Order.objects.filter(
                vendor_orders__shipment__status=Shipment.STATUS_SHIPPED
            ).distinct().count(),
            "delivered_orders": Order.objects.filter(
                vendor_orders__shipment__status=Shipment.STATUS_DELIVERED
            ).distinct().count(),
        })


# =========================
# ADMIN: SYSTEM STATS
# =========================
class AdminSystemStatsAPI(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        last_30 = now().date() - timedelta(days=30)

        daily_stats = (
            Order.objects
            .filter(created_at__date__gte=last_30)
            .values("created_at__date")
            .annotate(
                revenue=Sum("total_amount"),
                orders=Count("id"),
            )
            .order_by("created_at__date")
        )

        return Response({
            "chart_data": list(daily_stats),
            "total_products": Product.objects.count(),
            "new_users_last_30": User.objects.filter(
                date_joined__date__gte=last_30
            ).count(),
        })


# =========================
# ADMIN: CUSTOMERS
# =========================
class AdminCustomerViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = AdminCustomerSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["username", "email"]

    def get_queryset(self):
        return (
            User.objects
            .filter(is_staff=False)
            .annotate(
                total_orders=Count("orders"),
                total_spent=Sum("orders__total_amount"),
                last_order_at=Max("orders__created_at"),
            )
            .order_by("-date_joined")
        )


# =========================
# ADMIN: ORDERS
# =========================
class AdminOrderListAPI(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = AdminOrderListSerializer

    def get_queryset(self):
        return (
            Order.objects
            .select_related("user")
            .annotate(items_count=Count("items"))
            .order_by("-created_at")
        )


class AdminOrderDetailAPI(generics.RetrieveAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = AdminOrderDetailSerializer

    queryset = (
        Order.objects
        .select_related("user")
        .prefetch_related(
            "items",
            "vendor_orders",
            "vendor_orders__vendor",
            "vendor_orders__shipment",
            "vendor_orders__shipment__events",
        )
    )


# =========================
# ADMIN: PRODUCTS (🔥 FORCED SERIALIZER)
# =========================
class AdminProductListAPI(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        qs = Product.objects.select_related("vendor").order_by("-created_at")
        serializer = AdminProductSerializer(qs, many=True)
        return Response(serializer.data)


class AdminApproveProductAPI(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        product.is_approved = True
        product.is_active = True
        product.save(update_fields=["is_approved", "is_active"])
        return Response({"status": "APPROVED"})


# =========================
# ADMIN: VENDORS
# =========================
class AdminVendorListAPI(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        vendors = Vendor.objects.select_related("owner").order_by("-created_at")
        return Response([
            {
                "id": v.id,
                "name": v.name,
                "owner_email": v.owner.email,
                "is_approved": v.is_approved,
                "is_active": v.is_active,
            }
            for v in vendors
        ])


class AdminApproveVendorAPI(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, vendor_id):
        vendor = get_object_or_404(Vendor, id=vendor_id)
        vendor.is_approved = True
        vendor.is_active = True
        vendor.save(update_fields=["is_approved", "is_active"])
        return Response({"status": "APPROVED"})


class AdminRejectVendorAPI(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, vendor_id):
        vendor = get_object_or_404(Vendor, id=vendor_id)
        vendor.is_active = False
        vendor.is_approved = False
        vendor.save(update_fields=["is_active", "is_approved"])
        Product.objects.filter(vendor=vendor).update(is_active=False)
        return Response({"status": "REJECTED"})
