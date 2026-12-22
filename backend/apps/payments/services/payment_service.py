# apps/payments/services/payment_service.py

from decimal import Decimal

from django.db import transaction
from django.core.exceptions import ValidationError

from apps.orders.models import Order
from apps.payments.models import Payment
from apps.inventory.services.mark_sold import mark_reservations_sold


@transaction.atomic
def mark_payment_success(
    *, 
    order_id: int, 
    gateway: str, 
    gateway_order_id: str = None,
    gateway_payment_id: str = None,
    method: str = None,
    payer_email: str = None,
    amount: Decimal = None,
    raw_payload: dict = None,
    **kwargs
):
    """
    FINAL authority for payment success.
    """
    payment_id = gateway_payment_id
    email = payer_email
    raw = raw_payload or {}

    if not payment_id:
        raise ValidationError("Missing gateway payment_id")

    # -------------------------------------------------
    # 1️⃣ LOCK ORDER
    # -------------------------------------------------
    order = Order.objects.select_for_update().get(id=order_id)

    # -------------------------------------------------
    # 2️⃣ IDEMPOTENCY (GATEWAY LEVEL)
    # -------------------------------------------------
    existing = Payment.objects.filter(
        gateway=gateway,
        gateway_payment_id=payment_id,
    ).first()

    if existing:
        return existing

    # -------------------------------------------------
    # 3️⃣ ORDER ALREADY PAID → RETURN EXISTING PAYMENT
    # -------------------------------------------------
    success_payment = Payment.objects.filter(
        order=order,
        status=Payment.STATUS_SUCCESS,
    ).first()

    if success_payment:
        return success_payment

    # -------------------------------------------------
    # 4️⃣ CREATE PAYMENT
    # -------------------------------------------------
    payment = Payment.objects.create(
        order=order,
        gateway=gateway,
        gateway_order_id=gateway_order_id,
        gateway_payment_id=payment_id,
        method=method,
        payer_email=email,
        amount=Decimal(order.total_amount),
        status=Payment.STATUS_SUCCESS,
        raw_payload=raw,
    )

    # -------------------------------------------------
    # 5️⃣ UPDATE ORDER (BUSINESS STATE)
    # -------------------------------------------------
    if order.payment_status != Order.PAYMENT_PAID:
        order.payment_status = Order.PAYMENT_PAID
        order.order_status = Order.STATUS_CONFIRMED
        order.save(update_fields=["payment_status", "order_status"])

    # -------------------------------------------------
    # 6️⃣ INVENTORY: RESERVED → SOLD (CRITICAL)
    # -------------------------------------------------
    mark_reservations_sold(order_id=order.id)

    return payment
