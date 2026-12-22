from django.shortcuts import get_object_or_404
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError

from apps.vendor_panel.permissions import IsVendorUser
from apps.orders.models import VendorOrder
from apps.vendor_panel.serializers.read import VendorOrderReadSerializer
from apps.vendor_panel.serializers.order import VendorOrderStatusSerializer


class VendorOrderListAPI(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]

    def get(self, request):
        vendor = request.user.vendor

        vendor_orders = (
            VendorOrder.objects
            .filter(vendor=vendor)
            .select_related("order")
            .prefetch_related("items", "items__product")
            .order_by("-created_at")
        )

        return Response(
            VendorOrderReadSerializer(vendor_orders, many=True).data
        )


class VendorOrderDetailAPI(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]

    def get_object(self, vendor, pk):
        return get_object_or_404(
            VendorOrder.objects
            .select_related("order")
            .prefetch_related("items", "items__product"),
            pk=pk,
            vendor=vendor,
        )

    def get(self, request, pk):
        vendor_order = self.get_object(request.user.vendor, pk)
        return Response(
            VendorOrderReadSerializer(vendor_order).data
        )

    @transaction.atomic
    def patch(self, request, pk):
        vendor_order = self.get_object(request.user.vendor, pk)

        if "status" not in request.data:
            raise ValidationError(
                {"status": "This field is required"}
            )

        new_status = request.data["status"]

        # -------------------------------------------------
        # 🔒 VENDOR HARD GUARD (CRITICAL)
        # -------------------------------------------------
        if new_status in {
            VendorOrder.STATUS_SHIPPED,
            VendorOrder.STATUS_DELIVERED,
        }:
            raise ValidationError(
                "Vendors are not allowed to set this status"
            )

        serializer = VendorOrderStatusSerializer(
            instance=vendor_order,
            data={"status": new_status},
        )
        serializer.is_valid(raise_exception=True)

        # -------------------------------------------------
        # 🔁 ENFORCE DOMAIN RULES (SOURCE OF TRUTH)
        # -------------------------------------------------
        if not vendor_order.can_transition_to(new_status):
            raise ValidationError(
                f"Invalid status transition: "
                f"{vendor_order.status} → {new_status}"
            )

        serializer.save()
        vendor_order.refresh_from_db()

        return Response(
            VendorOrderReadSerializer(vendor_order).data
        )

# =========================
# VENDOR: READY TO SHIP
# =========================
class VendorReadyToShipAPI(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]

    def get(self, request):
        vendor = request.user.vendor

        qs = (
            VendorOrder.objects
            .filter(
                vendor=vendor,
                status=VendorOrder.STATUS_PACKED,
                shipment__status="REQUESTED",
            )
            .select_related("order", "shipment")
            .prefetch_related("items")
            .order_by("-created_at")
        )

        return Response(
            VendorOrderReadSerializer(qs, many=True).data
        )


# =========================
# VENDOR: IN TRANSIT
# =========================
class VendorInTransitAPI(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]

    def get(self, request):
        vendor = request.user.vendor

        qs = (
            VendorOrder.objects
            .filter(
                vendor=vendor,
                shipment__status="SHIPPED",
            )
            .select_related("order", "shipment")
            .prefetch_related("items")
            .order_by("-created_at")
        )

        return Response(
            VendorOrderReadSerializer(qs, many=True).data
        )


# =========================
# VENDOR: DELIVERED / RTO
# =========================
class VendorCompletedOrdersAPI(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]

    def get(self, request):
        vendor = request.user.vendor

        qs = (
            VendorOrder.objects
            .filter(
                vendor=vendor,
                status__in=[
                    VendorOrder.STATUS_DELIVERED,
                    VendorOrder.STATUS_RTO,
                    VendorOrder.STATUS_CANCELLED,
                ],
            )
            .select_related("order", "shipment")
            .prefetch_related("items")
            .order_by("-created_at")
        )

        return Response(
            VendorOrderReadSerializer(qs, many=True).data
        )
