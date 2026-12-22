from decimal import Decimal
from django.db import transaction
from django.core.exceptions import ValidationError

from apps.payments.models import Refund, Payment, VendorPayout
from apps.common.kafka_client import publish


@transaction.atomic
def mark_refund_success(
    *,
    refund_id: int,
    gateway_refund_id: str,
    raw_payload: dict,
):
    refund = Refund.objects.select_for_update().get(id=refund_id)

    if refund.status == Refund.STATUS_SUCCESS:
        return refund  # idempotent

    payment = refund.payment
    order = payment.order

    # -------------------------------------------------
    # 1️⃣ MARK REFUND SUCCESS
    # -------------------------------------------------
    refund.gateway_refund_id = gateway_refund_id
    refund.raw_payload = raw_payload
    refund.status = Refund.STATUS_SUCCESS
    refund.save(update_fields=[
        "gateway_refund_id",
        "raw_payload",
        "status",
    ])

    # -------------------------------------------------
    # 2️⃣ UPDATE PAYMENT
    # -------------------------------------------------
    payment.refunded_amount += refund.amount

    if payment.refunded_amount >= payment.amount:
        payment.status = Payment.STATUS_REFUNDED
    else:
        payment.status = getattr(Payment, "STATUS_PARTIALLY_REFUNDED", Payment.STATUS_SUCCESS)

    payment.save(update_fields=["refunded_amount", "status"])

    # -------------------------------------------------
    # 3️⃣ REVERSE INVENTORY (CRITICAL)
    # -------------------------------------------------
    from apps.inventory.services.refund import refund_order
    refund_order(order=order)

    # -------------------------------------------------
    # 4️⃣ ADJUST PAYOUTS SAFELY
    # -------------------------------------------------
    _adjust_vendor_payouts(payment, refund.amount)

    # -------------------------------------------------
    # 5️⃣ ORDER STATUS
    # -------------------------------------------------
    if payment.status == Payment.STATUS_REFUNDED:
        order.order_status = order.STATUS_REFUNDED
        order.save(update_fields=["order_status"])

    # -------------------------------------------------
    # 6️⃣ EMIT EVENT
    # -------------------------------------------------
    publish(
        "refund.success",
        {
            "order_id": order.id,
            "payment_id": payment.id,
            "refund_amount": float(refund.amount),
        },
    )

    return refund



def _adjust_vendor_payouts(payment: Payment, refund_amount: Decimal):
    payouts = (
        VendorPayout.objects
        .select_for_update()
        .filter(order=payment.order)
        .order_by("id")
    )

    if not payouts.exists():
        return

    total_gross = sum(p.gross_amount for p in payouts)
    remaining = refund_amount

    for i, payout in enumerate(payouts):
        if remaining <= Decimal("0.00"):
            break

        if i == len(payouts) - 1:
            delta = remaining  # rounding fix
        else:
            ratio = payout.gross_amount / total_gross
            delta = (refund_amount * ratio).quantize(Decimal("0.01"))

        # SAFETY
        delta = min(delta, payout.gross_amount)

        payout.gross_amount -= delta
        payout.net_amount -= delta
        payout.status = VendorPayout.STATUS_ADJUSTED
        payout.save(update_fields=["gross_amount", "net_amount", "status"])

        remaining -= delta
