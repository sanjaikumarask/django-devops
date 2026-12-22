# apps/inventory/services/reservation.py

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.timezone import now

from apps.inventory.models import Inventory, InventoryReservation
from apps.inventory.services.stock import (
    move_available_to_reserved,
    move_reserved_to_available,
)


# ============================================================
# RESERVE STOCK
# ============================================================
@transaction.atomic
def reserve_stock(*, product, vendor, quantity: int, order_id, expires_at):
    """
    Reserve stock during checkout.

    Guarantees:
    - No oversell
    - Idempotent per (order_id, inventory)
    - Concurrency-safe
    """

    if quantity <= 0:
        raise ValidationError("Quantity must be positive")

    inventory = (
        Inventory.objects
        .select_for_update()
        .get(product=product, vendor=vendor)
    )

    existing = InventoryReservation.objects.filter(
        inventory=inventory,
        order_id=str(order_id),
        status=InventoryReservation.STATUS_RESERVED,
    ).first()

    if existing:
        if str(order_id).startswith("CART:"):
            delta = quantity - existing.quantity
            if delta > 0:
                move_available_to_reserved(inventory=inventory, quantity=delta)
            elif delta < 0:
                move_reserved_to_available(inventory=inventory, quantity=-delta)
            existing.quantity = quantity
            existing.expires_at = expires_at
            existing.save(update_fields=["quantity", "expires_at"])
            return existing
        if existing.quantity != quantity:
            raise ValidationError("Reservation quantity mismatch")
        return existing

    move_available_to_reserved(
        inventory=inventory,
        quantity=quantity,
    )

    return InventoryReservation.objects.create(
        inventory=inventory,
        order_id=str(order_id),
        quantity=quantity,
        expires_at=expires_at,   # ✅ NO EXPIRY VALIDATION HERE
        status=InventoryReservation.STATUS_RESERVED,
    )


# ============================================================
# RELEASE SINGLE RESERVATION
# ============================================================
@transaction.atomic
def release_reservation(reservation: InventoryReservation):
    """
    Release a single reservation.
    Idempotent.
    """

    if reservation.status != InventoryReservation.STATUS_RESERVED:
        return

    move_reserved_to_available(
        inventory=reservation.inventory,
        quantity=reservation.quantity,
    )

    reservation.status = InventoryReservation.STATUS_RELEASED
    reservation.save(update_fields=["status"])


# ============================================================
# EXPIRE RESERVATIONS
# ============================================================
@transaction.atomic
def expire_reservations(now_ts=None):
    """
    Expire stale reservations.
    Safe under concurrency.
    """

    if now_ts is None:
        now_ts = now()

    reservations = (
        InventoryReservation.objects
        .select_for_update()
        .select_related("inventory")
        .filter(
            status=InventoryReservation.STATUS_RESERVED,
            expires_at__lte=now_ts,
        )
    )

    for reservation in reservations:
        move_reserved_to_available(
            inventory=reservation.inventory,
            quantity=reservation.quantity,
        )

        reservation.status = InventoryReservation.STATUS_RELEASED
        reservation.save(update_fields=["status"])
