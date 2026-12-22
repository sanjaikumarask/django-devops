from django.db import transaction

from apps.orders.models import Order
from apps.inventory.services.mark_sold import mark_reservations_sold


@transaction.atomic
def handle_payment_success(*, order_id: int, payment_id: str):
    """
    SINGLE SOURCE OF TRUTH for payment success
    """

    order = Order.objects.select_for_update().get(id=order_id)

    if order.payment_status == Order.PAYMENT_PAID:
        return  # idempotent (webhooks can repeat)

    # 1️⃣ Mark order paid & confirmed
    order.payment_status = Order.PAYMENT_PAID
    order.order_status = Order.STATUS_CONFIRMED
    order.payment_id = payment_id
    order.save(update_fields=["payment_status", "order_status", "payment_id"])

    # 2️⃣ Convert RESERVED → SOLD
    mark_reservations_sold(order_id=str(order.id))
