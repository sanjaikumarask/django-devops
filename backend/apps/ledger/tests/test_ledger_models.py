import pytest
from decimal import Decimal
from apps.ledger.models import VendorLedger


@pytest.mark.django_db
def test_vendor_ledger_created_successfully(vendor_with_vendor_order):
    vendor, vendor_order = vendor_with_vendor_order

    ledger = VendorLedger.objects.create(
        vendor=vendor,
        vendor_order=vendor_order,
        gross_amount=Decimal("1000.00"),
        commission_amount=Decimal("100.00"),
        net_amount=Decimal("900.00"),
    )

    assert ledger.status == VendorLedger.STATUS_PENDING
    assert ledger.vendor == vendor
    assert ledger.vendor_order == vendor_order


@pytest.mark.django_db
def test_vendor_ledger_enforces_one_to_one_vendor_order(vendor_with_vendor_order):
    vendor, vendor_order = vendor_with_vendor_order

    VendorLedger.objects.create(
        vendor=vendor,
        vendor_order=vendor_order,
        gross_amount=1000,
        commission_amount=100,
        net_amount=900,
    )

    with pytest.raises(Exception):
        VendorLedger.objects.create(
            vendor=vendor,
            vendor_order=vendor_order,
            gross_amount=1000,
            commission_amount=100,
            net_amount=900,
        )
