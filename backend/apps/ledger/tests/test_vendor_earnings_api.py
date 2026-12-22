import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.ledger.models import VendorLedger


@pytest.mark.django_db
def test_vendor_earnings_summary(vendor_with_vendor_order):
    vendor, vendor_order = vendor_with_vendor_order

    VendorLedger.objects.create(
        vendor=vendor,
        vendor_order=vendor_order,
        gross_amount=1000,
        commission_amount=100,
        net_amount=900,
        status=VendorLedger.STATUS_PENDING,
    )

    client = APIClient()
    client.force_authenticate(user=vendor.owner)

    url = reverse("ledger:vendor-earnings")  # ✅ FIX
    response = client.get(url)

    assert response.status_code == 200

    data = response.json()
    assert data["total_earned"] == 900
    assert data["pending_payout"] == 900
    assert data["settled_amount"] == 0
    assert len(data["ledger"]) == 1
