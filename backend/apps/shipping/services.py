import logging
from django.conf import settings
from django.db import transaction

from apps.shipping.models import Shipment
from apps.shipping.shiprocket import ShiprocketService, ShiprocketError
from apps.orders.models import VendorOrder, Order

logger = logging.getLogger(__name__)


class ShipmentService:
    """
    Shipment lifecycle orchestrator.

    RULES:
    - Shipment is the SOURCE OF TRUTH
    - Shiprocket calls must be idempotent
    - Terminal states are immutable
    """

    def __init__(self):
        self.client = ShiprocketService()

    # ===============================
    # REQUEST SHIPMENT (INTENT ONLY)
    # ===============================
    @transaction.atomic
    def request_shipment(self, shipment_id: int) -> Shipment:
        shipment = Shipment.objects.select_for_update().get(id=shipment_id)

        if shipment.status not in {Shipment.STATUS_CREATED, Shipment.STATUS_FAILED}:
            logger.info(
                "Request ignored | shipment=%s status=%s",
                shipment.id,
                shipment.status,
            )
            return shipment

        shipment.status = Shipment.STATUS_REQUESTED
        shipment.error_message = None  # ✅ Reset error on retry
        shipment.save(update_fields=["status", "error_message"])


        logger.info("Shipment %s marked REQUESTED", shipment.id)
        return shipment

    # ===============================
    # FULFILL SHIPMENT (REAL SHIPPING)
    # ===============================
    @transaction.atomic
    def fulfill_shipment(self, shipment_id: int) -> Shipment:
        if not settings.SHIPROCKET_ENABLED:
            raise RuntimeError("Shipping disabled")

        shipment = Shipment.objects.select_for_update().get(id=shipment_id)

        # ❌ HARD STOP on terminal states
        if shipment.status in Shipment.TERMINAL_STATES:
            raise RuntimeError(
                f"Shipment {shipment.id} already terminal ({shipment.status})"
            )

        if shipment.status != Shipment.STATUS_REQUESTED:
            raise RuntimeError(
                f"Invalid shipment state → {shipment.status}"
            )

        vendor_order = shipment.vendor_order
        order = vendor_order.order

        try:
            # -------------------------------------------------
            # 1️⃣ CREATE SHIPMENT AT SHIPROCKET
            # -------------------------------------------------
            if not shipment.shiprocket_shipment_id:
                data = self.client.create_shipment(shipment)

                shipment.shiprocket_order_id = data["shiprocket_order_id"]
                shipment.shiprocket_shipment_id = data["shiprocket_shipment_id"]

                # 🔥 SAVE IMMEDIATELY (IDEMPOTENCY GUARANTEE)
                shipment.save(update_fields=[
                    "shiprocket_order_id",
                    "shiprocket_shipment_id",
                ])

            # -------------------------------------------------
            # 2️⃣ ASSIGN AWB (POINT OF NO RETURN)
            # -------------------------------------------------
            if not shipment.awb_code:
                awb = self.client.assign_awb(shipment)

                shipment.awb_code = awb["awb_code"]
                shipment.courier_name = awb.get("courier_name")
                shipment.provider_status = awb.get("provider_status")

            # -------------------------------------------------
            # 3️⃣ FINAL STATE COMMIT
            # -------------------------------------------------
            shipment.status = Shipment.STATUS_SHIPPED
            shipment.save()

            vendor_order.status = VendorOrder.STATUS_SHIPPED
            vendor_order.save(update_fields=["status"])

            # Guard delivery state
            if order.delivery_status not in {
                Order.DELIVERY_DELIVERED,
                Order.DELIVERY_CANCELLED,
            }:
                order.delivery_status = Order.DELIVERY_SHIPPED
                order.save(update_fields=["delivery_status"])

            logger.info(
                "Shipment SHIPPED | shipment=%s vendor_order=%s awb=%s",
                shipment.id,
                vendor_order.id,
                shipment.awb_code,
            )

        except ShiprocketError as exc:
            # ✅ BUSINESS FAILURE — MUST BE PERSISTED
            shipment.status = Shipment.STATUS_FAILED
            shipment.error_message = str(exc)
            shipment.save(update_fields=["status", "error_message"])

            logger.exception(
                "Shiprocket failure | shipment=%s",
                shipment.id,
            )

            # ❗ DO NOT RAISE — or transaction will rollback
            return shipment

        return shipment
