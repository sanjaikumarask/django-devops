# apps/payments/services/failure_service.py

from django.db import transaction

from apps.orders.models import Order
from apps.payments.models import Payment
from apps.inventory.services.release import release_order_reservations
from apps.common.kafka_client import publish


@transaction.atomic
def mark_payment_failed(
    *,
    order_id: int,
    gateway: str,
    reason: str,
    raw_payload: dict | None = None,
):
    """
    Hard payment failure.

    Guarantees:
    - Idempotent
    - Inventory-safe
    - Order-safe
    """

    # -------------------------------------------------
    # 1️⃣ LOCK ORDER
    # -------------------------------------------------
    order = Order.objects.select_for_update().get(id=order_id)

    # -------------------------------------------------
    # 2️⃣ PAID ORDERS CANNOT FAIL
    # -------------------------------------------------
    if order.payment_status == Order.PAYMENT_PAID:
        return  # idempotent no-op

    # -------------------------------------------------
    # 3️⃣ IDEMPOTENCY (FAILURE LEVEL)
    # -------------------------------------------------
    existing = Payment.objects.filter(
        order=order,
        gateway=gateway,
        status=Payment.STATUS_FAILED,
    ).first()

    if existing:
        return existing

    # -------------------------------------------------
    # 4️⃣ RECORD FAILURE (NON-ACCOUNTING)
    # -------------------------------------------------
    payment = Payment.objects.create(
        order=order,
        gateway=gateway,
        amount=order.total_amount,
        status=Payment.STATUS_FAILED,
        raw_payload=raw_payload or {"reason": reason},
    )

    # -------------------------------------------------
    # 5️⃣ MARK ORDER FAILED
    # -------------------------------------------------
    order.payment_status = Order.PAYMENT_FAILED
    order.order_status = Order.STATUS_FAILED
    order.save(update_fields=["payment_status", "order_status"])

    # -------------------------------------------------
    # 6️⃣ RELEASE RESERVED INVENTORY
    # -------------------------------------------------
    release_order_reservations(order_id=order.id)

    # -------------------------------------------------
    # 7️⃣ EMIT EVENT
    # -------------------------------------------------
    publish(
        "payment.failed",
        {
            "order_id": order.id,
            "reason": reason,
        },
    )

    return payment
