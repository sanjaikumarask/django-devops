from django.db import transaction

from apps.orders.models import VendorOrder
from apps.orders.services.order_status import recompute_order_delivery_status
from apps.payments.models import Payment
from apps.payments.services.refund_service import create_refund
from apps.ledger.services import mark_vendor_ledger_failed

@transaction.atomic
def handle_vendor_order_rto(vendor_order_id: int, source="shiprocket"):
    """
    Handles RTO for ONE vendor order.
    Fully idempotent, side-effect safe.
    """

    vendor_order = VendorOrder.objects.select_for_update().get(
        id=vendor_order_id
    )

    already_rto = vendor_order.status == "RTO"

    if not already_rto:
        vendor_order.status = "RTO"
        vendor_order.save(update_fields=["status"])

        # -------------------------
        # PAYMENT (OPTIONAL — COD SAFE)
        # -------------------------
        payment = (
            Payment.objects
            .select_for_update()
            .filter(order=vendor_order.order)
            .order_by("-created_at")
            .first()
        )

        if payment:
            refundable = payment.refundable_amount()
            if refundable > 0:
                create_refund(
                    payment_id=payment.id,
                    amount=vendor_order.subtotal,
                    reason="RTO",
                    idempotency_key=f"RTO-{vendor_order.id}",
                )

    # -------------------------
    # VENDOR PAYOUT → FAILED (ALWAYS SAFE)
    # -------------------------
    mark_vendor_ledger_failed(
        vendor_order_id=vendor_order.id,
        reason="RTO via Shiprocket",
    )

    # -------------------------
    # RECOMPUTE DELIVERY
    # -------------------------
    recompute_order_delivery_status(vendor_order.order)
