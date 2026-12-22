import logging
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.shipping.models import Shipment
from apps.shipping.tasks import fulfill_shipment_task

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Re-enqueue REQUESTED shipments for fulfillment (SAFE)"

    def handle(self, *args, **options):
        qs = (
            Shipment.objects
            .filter(status="REQUESTED")
            .order_by("id")[:50]
        )

        if not qs.exists():
            logger.info("No REQUESTED shipments to re-enqueue")
            return

        for shipment in qs:
            try:
                with transaction.atomic():
                    shipment = (
                        Shipment.objects
                        .select_for_update()
                        .get(id=shipment.id)
                    )

                    if shipment.status != "REQUESTED":
                        continue

                    fulfill_shipment_task.delay(shipment.id)
                    logger.info(
                        "Re-enqueued shipment %s for fulfillment",
                        shipment.id,
                    )

            except Exception as exc:
                logger.exception(
                    "Failed to re-enqueue shipment %s → %s",
                    shipment.id,
                    exc,
                )
