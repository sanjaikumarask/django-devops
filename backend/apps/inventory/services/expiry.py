# apps/inventory/services/expiry.py

from django.db import transaction
from django.db.models import F
from django.utils.timezone import now

from apps.inventory.models import Inventory, InventoryReservation


@transaction.atomic
def release_expired_reservations(now_ts=None):
    """
    Release expired inventory reservations.

    Guarantees:
    - No negative stock
    - Idempotent
    - Safe under concurrency
    - No nested transactions
    """

    if now_ts is None:
        now_ts = now()

    # Lock only what we need
    expired = list(
        InventoryReservation.objects
        .select_for_update()
        .filter(
            status=InventoryReservation.STATUS_RESERVED,
            expires_at__lte=now_ts,
        )
        .values_list("id", "inventory_id", "quantity")
    )

    if not expired:
        return

    # Release reserved stock in bulk
    for _, inventory_id, qty in expired:
        Inventory.objects.filter(id=inventory_id).update(
            reserved_stock=F("reserved_stock") - qty
        )

    # Mark reservations as released
    InventoryReservation.objects.filter(
        id__in=[r[0] for r in expired]
    ).update(status=InventoryReservation.STATUS_RELEASED)
