import pytest
from apps.payments.models import VendorPayout
from apps.payments.services.payout_service import create_vendor_payouts


@pytest.mark.django_db
def test_payout_idempotency(payment_success):
    create_vendor_payouts(payment=payment_success)
    create_vendor_payouts(payment=payment_success)

    payouts = VendorPayout.objects.filter(order=payment_success.order)
    assert payouts.count() == 2
