from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework import status

from django.shortcuts import get_object_or_404
from django.db import transaction

from apps.orders.models import VendorOrder
from apps.shipping.models import Shipment
from apps.shipping.services import ShipmentService


class AdminCreateShipmentAPI(APIView):
    permission_classes = [IsAdminUser]

    @transaction.atomic
    def post(self, request, vendor_order_id):
        vendor_order = get_object_or_404(
            VendorOrder,
            id=vendor_order_id,
            status=VendorOrder.STATUS_PACKED,
        )

        if hasattr(vendor_order, "shipment"):
            return Response(
                {"detail": "Shipment already exists"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        shipment = Shipment.objects.create(
            vendor_order=vendor_order,
            status=Shipment.STATUS_CREATED,
        )

        ShipmentService().request_shipment(shipment.id)
        shipment.refresh_from_db()

        return Response(
            {
                "shipment_id": shipment.id,
                "status": shipment.status,
            },
            status=status.HTTP_201_CREATED,
        )


class AdminShipShipmentAPI(APIView):
    permission_classes = [IsAdminUser]

    @transaction.atomic
    def post(self, request, shipment_id):
        shipment = get_object_or_404(
            Shipment,
            id=shipment_id,
            status=Shipment.STATUS_REQUESTED,
        )

        service = ShipmentService()
        shipment = service.fulfill_shipment(shipment.id)
        shipment.refresh_from_db()

        # ✅ THIS IS THE MISSING LOGIC
        if shipment.status == Shipment.STATUS_FAILED:
            return Response(
                {
                    "shipment_id": shipment.id,
                    "status": shipment.status,
                    "error": shipment.error_message,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "shipment_id": shipment.id,
                "status": shipment.status,
                "awb_code": shipment.awb_code,
                "courier_name": shipment.courier_name,
            },
            status=status.HTTP_200_OK,
        )
