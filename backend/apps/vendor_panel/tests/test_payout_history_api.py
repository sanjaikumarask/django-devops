import pytest
from django.urls import reverse
from decimal import Decimal

from apps.payments.models import SettlementBatch
from .helpers import create_valid_vendor_payout


@pytest.mark.django_db
def test_payout_history_only_vendor_data(auth_client, vendor_user):
    settlement = SettlementBatch.objects.create(
        period_start="2024-01-01",
        period_end="2024-01-07",
    )

    create_valid_vendor_payout(
        vendor=vendor_user.vendor,
        settlement_batch=settlement,
        status="PAID",
        gross=Decimal("200.00"),
        commission=Decimal("20.00"),
    )

    res = auth_client.get(reverse("vendor-payout-history"))

    assert res.status_code == 200
    data = res.json()

    assert len(data) == 1
    assert data[0]["total_amount"] == "180.00"
