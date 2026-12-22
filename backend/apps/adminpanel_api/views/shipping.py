from django.db import transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework import generics, status

from apps.orders.models import Order, VendorOrder
from apps.shipping.models import Shipment

from apps.adminpanel_api.serializers import AdminOrderListSerializer


class AdminReadyToShipAPI(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = AdminOrderListSerializer

    def get_queryset(self):
        return (
            Order.objects
            .filter(
                payment_status=Order.PAYMENT_PAID,
                vendor_orders__status=VendorOrder.STATUS_PACKED,
                vendor_orders__shipment__isnull=True,
            )
            .distinct()
            .annotate(items_count=Count("items"))
            .order_by("-created_at")
        )


class AdminInTransitAPI(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = AdminOrderListSerializer

    def get_queryset(self):
        return (
            Order.objects
            .filter(vendor_orders__shipment__status=Shipment.STATUS_SHIPPED)
            .distinct()
            .annotate(items_count=Count("items"))
            .order_by("-created_at")
        )


class AdminDeliveredAPI(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = AdminOrderListSerializer

    def get_queryset(self):
        return (
            Order.objects
            .filter(vendor_orders__shipment__status=Shipment.STATUS_DELIVERED)
            .distinct()
            .annotate(items_count=Count("items"))
            .order_by("-created_at")
        )


class AdminCreateShipmentAPI(APIView):
    permission_classes = [IsAdminUser]

    @transaction.atomic
    def post(self, request, vendor_order_id):
        vendor_order = get_object_or_404(
            VendorOrder.objects.select_for_update(),
            id=vendor_order_id,
        )

        if vendor_order.status != VendorOrder.STATUS_PACKED:
            return Response(
                {"error": "Vendor order must be PACKED"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if hasattr(vendor_order, "shipment"):
            return Response(
                {"error": "Shipment already exists"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        shipment = Shipment.objects.create(
            vendor_order=vendor_order,
            status=Shipment.STATUS_CREATED,
        )

        return Response(
            {
                "shipment_id": shipment.id,
                "status": shipment.status,
            },
            status=status.HTTP_201_CREATED,
        )
