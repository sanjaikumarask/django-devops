from django.db import transaction
from django.core.exceptions import ValidationError

from apps.inventory.models import InventoryReservation, InventoryLog
from apps.inventory.services.reservation import release_reservation
from apps.orders.models import Order


@transaction.atomic
def release_order_reservations(*, order_id: int):
    order = (
        Order.objects
        .select_for_update()
        .get(id=order_id)
    )

    if order.payment_status == Order.PAYMENT_PAID:
        raise ValidationError("Cannot release inventory for PAID order")

    reservations = (
        InventoryReservation.objects
        .select_for_update()
        .select_related("inventory")
        .filter(
            order_id=str(order_id),
            status=InventoryReservation.STATUS_RESERVED,
        )
    )

    for reservation in reservations:
        release_reservation(reservation)

        InventoryLog.objects.create(
            inventory=reservation.inventory,
            change=reservation.quantity,
            reason="Order cancelled / payment failed",
            reference_type="order",
            reference_id=str(order_id),
        )

    if order.order_status != Order.STATUS_CANCELLED:
        order.order_status = Order.STATUS_CANCELLED
        order.save(update_fields=["order_status"])


# apps/inventory/services/release.py

# Backward-compatible alias (tests expect this name)
cancel_order_reservations = release_order_reservations
