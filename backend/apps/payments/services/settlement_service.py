# apps/payments/services/settlement_service.py

from decimal import Decimal
from django.db import transaction
from django.utils.timezone import now

from apps.payments.models import VendorPayout, SettlementBatch


@transaction.atomic
def create_settlement_batch(*, period_start, period_end):
    """
    Groups pending vendor payouts into a settlement batch.
    NO money movement here.
    """

    payouts = (
        VendorPayout.objects
        .select_for_update()
        .filter(
            status=VendorPayout.STATUS_PENDING,
            created_at__date__gte=period_start,
            created_at__date__lte=period_end,
        )
    )

    if not payouts.exists():
        return None

    total_amount = sum(
        (p.net_amount for p in payouts),
        Decimal("0.00"),
    )

    batch = SettlementBatch.objects.create(
        period_start=period_start,
        period_end=period_end,
        total_amount=total_amount,
        status=SettlementBatch.STATUS_PROCESSING,
    )

    payouts.update(
        settlement_batch=batch,
        status=VendorPayout.STATUS_PAID,
    )

    return batch




from django.db import transaction
from django.utils.timezone import now

from apps.payments.models import SettlementBatch, VendorPayout
from apps.ledger.services import create_ledger_entry


@transaction.atomic
def mark_settlement_paid(*, batch_id: int, bank_reference: str):
    """
    FINAL authority when vendor bank transfer succeeds.
    THIS IS REAL MONEY MOVEMENT.
    """

    batch = (
        SettlementBatch.objects
        .select_for_update()
        .get(id=batch_id)
    )

    if batch.status == SettlementBatch.STATUS_PAID:
        return batch  # idempotent

    payouts = (
        VendorPayout.objects
        .select_for_update()
        .filter(
            settlement_batch=batch,
            status=VendorPayout.STATUS_PAID,
        )
    )

    for payout in payouts:
        create_ledger_entry(
            reference_type="SETTLEMENT",
            reference_id=str(payout.id),
            debit=payout.net_amount,
        )

    batch.status = SettlementBatch.STATUS_PAID
    batch.executed_at = now()
    batch.save(update_fields=["status", "executed_at"])

    return batch

