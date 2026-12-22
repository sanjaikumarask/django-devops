# apps/inventory/services/stock.py

from django.db import transaction
from django.core.exceptions import ValidationError

from apps.inventory.models import Inventory

from django.db.models import F, Sum


def get_available_stock(inventory: Inventory) -> int:
    return (
        inventory.total_stock
        - inventory.reserved_stock
        - inventory.sold_stock
    )


@transaction.atomic
def move_available_to_reserved(*, inventory: Inventory, quantity: int):
    """
    AVAILABLE → RESERVED
    """

    if quantity <= 0:
        raise ValidationError("Quantity must be positive")

    inventory = Inventory.objects.select_for_update().get(id=inventory.id)

    available = get_available_stock(inventory)
    if available < quantity:
        raise ValidationError("Insufficient available stock")

    inventory.reserved_stock += quantity
    inventory.save(update_fields=["reserved_stock"])


@transaction.atomic
def move_reserved_to_available(*, inventory: Inventory, quantity: int):
    """
    RESERVED → AVAILABLE
    """

    if quantity <= 0:
        raise ValidationError("Quantity must be positive")

    inventory = Inventory.objects.select_for_update().get(id=inventory.id)

    if inventory.reserved_stock < quantity:
        raise ValidationError("Reserved stock mismatch")

    inventory.reserved_stock -= quantity
    inventory.save(update_fields=["reserved_stock"])


@transaction.atomic
def move_reserved_to_sold(*, inventory: Inventory, quantity: int):
    """
    RESERVED → SOLD
    """

    if quantity <= 0:
        raise ValidationError("Quantity must be positive")

    inventory = Inventory.objects.select_for_update().get(id=inventory.id)

    if inventory.reserved_stock < quantity:
        raise ValidationError("Reserved stock mismatch")

    inventory.reserved_stock -= quantity
    inventory.sold_stock += quantity
    inventory.save(update_fields=["reserved_stock", "sold_stock"])





def get_product_available_stock(*, product_id: int) -> int:
    """
    Read-only helper for UI layers (vendor/admin).
    SAFE: never mutates stock.
    """

    row = (
        Inventory.objects
        .filter(product_id=product_id)
        .aggregate(
            total=Sum(
                F("total_stock")
                - F("reserved_stock")
                - F("sold_stock")
            )
        )
    )

    return row["total"] or 0
