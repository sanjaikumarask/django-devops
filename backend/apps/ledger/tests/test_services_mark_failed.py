import pytest
from apps.ledger.models import VendorLedger
from apps.ledger.services import mark_vendor_ledger_failed


@pytest.mark.django_db
def test_mark_vendor_ledger_failed_success(vendor_with_vendor_order):
    vendor, vendor_order = vendor_with_vendor_order

    ledger = VendorLedger.objects.create(
        vendor=vendor,
        vendor_order=vendor_order,
        gross_amount=1000,
        commission_amount=100,
        net_amount=900,
    )

    mark_vendor_ledger_failed(
        vendor_order_id=vendor_order.id,
        reason="RTO",
    )

    ledger.refresh_from_db()
    assert ledger.status == VendorLedger.STATUS_FAILED
    assert ledger.failure_reason == "RTO"
    assert ledger.settled_at is not None


@pytest.mark.django_db
def test_mark_vendor_ledger_failed_idempotent(vendor_with_vendor_order):
    vendor, vendor_order = vendor_with_vendor_order

    ledger = VendorLedger.objects.create(
        vendor=vendor,
        vendor_order=vendor_order,
        gross_amount=1000,
        commission_amount=100,
        net_amount=900,
        status=VendorLedger.STATUS_FAILED,
    )

    mark_vendor_ledger_failed(
        vendor_order_id=vendor_order.id,
        reason="Ignored",
    )

    ledger.refresh_from_db()
    assert ledger.failure_reason is None
