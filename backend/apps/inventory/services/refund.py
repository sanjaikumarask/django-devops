from django.db import transaction
from django.core.exceptions import ValidationError

from apps.inventory.models import InventoryReservation, InventoryLog
from apps.inventory.services.stock import move_reserved_to_available
from apps.orders.models import Order


@transaction.atomic
def refund_order(*, order: Order):
    if order.payment_status != Order.PAYMENT_PAID:
        raise ValidationError("Cannot refund unpaid order")

    reservations = (
        InventoryReservation.objects
        .select_for_update()
        .select_related("inventory")
        .filter(
            order_id=str(order.id),
            status=InventoryReservation.STATUS_SOLD,
        )
    )

    if not reservations.exists():
        return  # idempotent

    for reservation in reservations:
        inventory = reservation.inventory
        qty = reservation.quantity

        # SOLD → AVAILABLE
        inventory.sold_stock -= qty
        inventory.save(update_fields=["sold_stock"])

        reservation.status = InventoryReservation.STATUS_RELEASED
        reservation.save(update_fields=["status"])

        InventoryLog.objects.create(
            inventory=inventory,
            change=qty,
            reason="Order refunded",
            reference_type="order",
            reference_id=str(order.id),
        )

    order.payment_status = Order.PAYMENT_REFUNDED
    order.save(update_fields=["payment_status"])
