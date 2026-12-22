from django.db import transaction
from django.utils.timezone import now

from apps.ledger.models import VendorLedger


@transaction.atomic
def mark_vendor_ledger_failed(*, vendor_order_id: int, reason: str):
    """
    Mark vendor payout as failed (RTO / cancellation).

    Safe if ledger does not exist yet.
    Idempotent.
    """

    ledger = (
        VendorLedger.objects
        .select_for_update()
        .filter(vendor_order_id=vendor_order_id)
        .first()
    )

    # ✅ Ledger not created yet → nothing to fail
    if not ledger:
        return

    if ledger.status == VendorLedger.STATUS_FAILED:
        return

    ledger.status = VendorLedger.STATUS_FAILED
    ledger.failure_reason = reason
    ledger.settled_at = now()
    ledger.save(
        update_fields=["status", "failure_reason", "settled_at"]
    )
