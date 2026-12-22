from decimal import Decimal
from django.db import transaction
from django.core.exceptions import ValidationError

from apps.payments.models import Payment, Refund
from apps.common.kafka_client import publish


@transaction.atomic
def create_refund(
    *,
    payment_id: int,
    amount: Decimal,
    reason: str,
):
    """
    Refund REQUEST authority (NO money movement).
    """

    if amount <= Decimal("0.00"):
        raise ValidationError("Refund amount must be positive")

    payment = Payment.objects.select_for_update().get(id=payment_id)

    # ✅ Refunds allowed only from SUCCESS payments
    if payment.status != Payment.STATUS_SUCCESS:
        raise ValidationError("Payment not refundable")

    refundable = payment.refundable_amount()

    if amount > refundable:
        raise ValidationError(
            f"Refund exceeds refundable amount: {refundable}"
        )

    refund = Refund.objects.create(
        payment=payment,
        amount=amount,
        reason=reason,
        status=Refund.STATUS_PENDING,
    )

    publish(
        "refund.requested",
        {
            "refund_id": refund.id,
            "payment_id": payment.id,
            "order_id": payment.order_id,
            "amount": float(amount),
            "reason": reason,
        },
    )

    return refund


@transaction.atomic
def mark_refund_success(
    *,
    refund_id: int,
    gateway_payload: dict,
):
    """
    Gateway-confirmed refund success.
    Idempotent.
    """

    refund = Refund.objects.select_for_update().get(id=refund_id)

    if refund.status == Refund.STATUS_SUCCESS:
        return refund

    refund.status = Refund.STATUS_SUCCESS
    refund.raw_payload = gateway_payload
    refund.save(update_fields=["status", "raw_payload"])

    payment = refund.payment
    payment.refunded_amount += refund.amount

    # -------------------------------------------------
    # PAYMENT STATUS
    # -------------------------------------------------
    if payment.refunded_amount == payment.amount:
        payment.status = Payment.STATUS_REFUNDED
    else:
        # Partial refund tracked by refunded_amount only
        payment.status = Payment.STATUS_SUCCESS

    payment.save(update_fields=["refunded_amount", "status"])

    # -------------------------------------------------
    # INVENTORY REVERSAL
    # -------------------------------------------------
    from apps.inventory.services.refund import refund_order
    refund_order(order=payment.order)

    # -------------------------------------------------
    # ORDER STATUS
    # -------------------------------------------------
    order = payment.order
    if payment.status == Payment.STATUS_REFUNDED:
        order.order_status = order.STATUS_REFUNDED
        order.save(update_fields=["order_status"])

    return refund
