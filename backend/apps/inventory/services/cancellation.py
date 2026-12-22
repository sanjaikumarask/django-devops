# apps/inventory/services/cancellation.py

from django.core.exceptions import ValidationError
from apps.inventory.services.release import release_order_reservations
from apps.orders.models import Order


def cancel_order_reservations(*, order_id: int):
    """
    PUBLIC API.

    Used when:
    - Payment failed
    - Order cancelled
    """

    if not isinstance(order_id, int):
        raise ValidationError("Invalid order_id")

    return release_order_reservations(order_id=order_id)
