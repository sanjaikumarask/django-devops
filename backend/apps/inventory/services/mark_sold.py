# apps/inventory/services/mark_sold.py

from django.db import transaction
from django.core.exceptions import ValidationError

from apps.inventory.models import InventoryReservation, InventoryLog


@transaction.atomic
def mark_reservations_sold(*, order_id: int):
    """
    INTERNAL helper.
    Moves RESERVED → SOLD inventory.
    """

    reservations = (
        InventoryReservation.objects
        .select_for_update()
        .select_related("inventory")
        .filter(
            order_id=str(order_id),
            status=InventoryReservation.STATUS_RESERVED,
        )
    )

    if not reservations.exists():
        return

    for reservation in reservations:
        inventory = reservation.inventory
        qty = reservation.quantity

        if inventory.reserved_stock < qty:
            raise ValidationError("Reserved stock mismatch")

        inventory.reserved_stock -= qty
        inventory.sold_stock += qty
        inventory.save(update_fields=["reserved_stock", "sold_stock"])

        reservation.status = InventoryReservation.STATUS_SOLD
        reservation.save(update_fields=["status"])

        InventoryLog.objects.create(
            inventory=inventory,
            change=-qty,
            reason="Payment success",
            reference_type="order",
            reference_id=str(order_id),
        )
