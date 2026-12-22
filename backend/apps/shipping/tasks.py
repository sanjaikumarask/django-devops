import logging
from celery import shared_task
from django.conf import settings

from apps.shipping.models import Shipment
from apps.shipping.services import ShipmentService
from apps.shipping.shiprocket import ShiprocketError

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    max_retries=3,
    autoretry_for=(),
    retry_backoff=60,
    retry_jitter=True,
)
def fulfill_shipment_task(self, shipment_id: int):
    """
    Fulfill a shipment via shipping provider.

    PRODUCTION GUARANTEES:
    - No DB locks during provider calls
    - Idempotent
    - ShipmentService is the single authority
    - Retries only when meaningful
    """

    # -------------------------------------------------
    # FAST EXIT: SHIPPING DISABLED
    # -------------------------------------------------
    if not settings.SHIPROCKET_ENABLED:
        logger.warning(
            "Shipping disabled. Skipping fulfillment for shipment %s",
            shipment_id,
        )
        return

    # -------------------------------------------------
    # FAST EXIT: SHIPMENT MISSING
    # -------------------------------------------------
    try:
        shipment = Shipment.objects.only("id", "status").get(id=shipment_id)
    except Shipment.DoesNotExist:
        logger.error("Shipment %s not found", shipment_id)
        return

    # -------------------------------------------------
    # TERMINAL STATE GUARD
    # -------------------------------------------------
    if shipment.status in Shipment.TERMINAL_STATES:
        logger.info(
            "Shipment %s already terminal (%s)",
            shipment.id,
            shipment.status,
        )
        return

    # -------------------------------------------------
    # DELEGATE TO DOMAIN SERVICE
    # -------------------------------------------------
    try:
        ShipmentService().fulfill_shipment(shipment_id)

    except ShiprocketError as exc:
        logger.exception(
            "Shiprocket error while fulfilling shipment %s",
            shipment_id,
        )

        # Provider errors ARE retryable
        raise self.retry(exc=exc)

    except Exception as exc:
        logger.exception(
            "Unexpected error while fulfilling shipment %s",
            shipment_id,
        )

        # Retry only in real shipping mode
        raise self.retry(exc=exc)
