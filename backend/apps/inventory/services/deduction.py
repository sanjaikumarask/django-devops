from django.db import transaction
from django.core.exceptions import ValidationError

from apps.inventory.models import InventoryReservation, InventoryLog
from apps.orders.models import Order


@transaction.atomic
def confirm_sale(*, order=None, order_id=None):
    """
    Confirm inventory AFTER payment success.

    Accepts:
    - order (Order instance)  ← internal / sync
    - order_id (str|int)      ← worker / async

    RESERVED → SOLD
    Idempotent
    """

    # 🔒 Normalize input
    if order is not None:
        if not isinstance(order, Order):
            raise ValidationError("Invalid order instance")
        order_id = str(order.id)

    elif order_id is not None:
        order_id = str(order_id)

    else:
        raise ValidationError("order or order_id required")

    reservations = (
        InventoryReservation.objects
        .select_for_update()
        .select_related("inventory")
        .filter(
            order_id=order_id,
            status=InventoryReservation.STATUS_RESERVED,
        )
    )

    if not reservations.exists():
        return  # ✅ idempotent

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
            reference_id=order_id,
        )
