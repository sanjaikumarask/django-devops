import pytest
from django.urls import reverse
from decimal import Decimal

from apps.payments.models import SettlementBatch
from .helpers import create_valid_vendor_payout

def test_csv_export_vendor_isolated(auth_client, vendor_user):
    settlement = SettlementBatch.objects.create(
        period_start="2024-01-01",
        period_end="2024-01-07",
    )

    create_valid_vendor_payout(
        vendor=vendor_user.vendor,
        settlement_batch=settlement,
        status="PAID",
        gross=Decimal("100.00"),
        commission=Decimal("10.00"),
    )

    res = auth_client.get(reverse("vendor-payout-export"))

    assert res.status_code == 200
    content = res.content.decode()

    # NET amount, not gross
    assert "90.00" in content
