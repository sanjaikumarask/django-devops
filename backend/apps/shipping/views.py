# apps/shipping/views.py

import logging
from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework import status

from kombu.exceptions import OperationalError

from apps.orders.models import VendorOrder
from apps.shipping.models import Shipment
from apps.shipping.services import ShipmentService
from apps.shipping.tasks import fulfill_shipment_task

logger = logging.getLogger(__name__)


@api_view(["POST"])
@permission_classes([IsAdminUser])
def ship_vendor_order(request, vendor_order_id):
    """
    Admin endpoint to REQUEST shipping.

    FLOW:
    - VendorOrder MUST be PACKED
    - Shipment CREATED → REQUESTED
    - Celery handles provider fulfillment
    """

    # -------------------------------
    # FEATURE FLAG
    # -------------------------------
    if not settings.SHIPROCKET_ENABLED:
        return Response(
            {"detail": "Shipping is disabled"},
            status=status.HTTP_403_FORBIDDEN,
        )

    with transaction.atomic():
        vendor_order = get_object_or_404(
            VendorOrder.objects.select_for_update(),
            id=vendor_order_id,
        )

        order = vendor_order.order

        # -------------------------------
        # VALIDATIONS
        # -------------------------------
        if order.payment_status != "PAID":
            return Response(
                {"detail": "Order is not paid"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if vendor_order.status != VendorOrder.STATUS_PACKED:
            return Response(
                {"detail": "Vendor order must be PACKED"},
                status=status.HTTP_409_CONFLICT,
            )

        # -------------------------------
        # SHIPMENT (IDEMPOTENT)
        # -------------------------------
        shipment, created = Shipment.objects.get_or_create(
            vendor_order=vendor_order,
            defaults={
                "provider": "SHIPROCKET",
                "status": "CREATED",
            },
        )

        # Terminal guard
        if shipment.status in Shipment.TERMINAL_STATES:
            return Response(
                {
                    "ok": True,
                    "shipment_id": shipment.id,
                    "shipment_status": shipment.status,
                },
                status=status.HTTP_200_OK,
            )

        # Mark shipment as REQUESTED (NO PROVIDER CALL)
        ShipmentService().request_shipment(shipment.id)

        # NOTE:
        # ❌ DO NOT change VendorOrder status here
        # ❌ DO NOT mark Order as IN_TRANSIT yet
        # These happen ONLY after AWB assignment

    # -------------------------------
    # ASYNC FULFILLMENT
    # -------------------------------
    try:
        fulfill_shipment_task.delay(shipment.id)
    except OperationalError:
        logger.error(
            "Celery unavailable. Shipment %s not dispatched",
            shipment.id,
            exc_info=True,
        )

    return Response(
        {
            "ok": True,
            "shipment_id": shipment.id,
            "shipment_status": "REQUESTED",
            "shipment_created": created,
        },
        status=status.HTTP_200_OK,
    )
