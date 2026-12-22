import pytest
from decimal import Decimal

from apps.payments.models import VendorPayout
from apps.payments.services.payout_service import create_vendor_payouts


@pytest.mark.django_db
def test_vendor_payouts_created(payment_success):
    create_vendor_payouts(payment=payment_success)

    payouts = VendorPayout.objects.filter(order=payment_success.order)
    assert payouts.count() == 2


@pytest.mark.django_db
def test_vendor_payout_amounts(payment_success):
    create_vendor_payouts(payment=payment_success)

    payouts = VendorPayout.objects.order_by("gross_amount")

    p1, p2 = payouts

    assert p1.gross_amount == Decimal("100.00")
    assert p1.commission_amount == Decimal("10.00")
    assert p1.net_amount == Decimal("90.00")

    assert p2.gross_amount == Decimal("200.00")
    assert p2.commission_amount == Decimal("20.00")
    assert p2.net_amount == Decimal("180.00")
