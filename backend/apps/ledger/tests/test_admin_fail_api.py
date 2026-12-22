import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

from apps.ledger.models import VendorLedger

User = get_user_model()


@pytest.mark.django_db
def test_admin_fail_pending_payout(vendor_with_vendor_order):
    vendor, vendor_order = vendor_with_vendor_order

    admin = User.objects.create_superuser(
        username="admin",
        email="a@test.com",
        password="pass",
    )

    ledger = VendorLedger.objects.create(
        vendor=vendor,
        vendor_order=vendor_order,
        gross_amount=1000,
        commission_amount=100,
        net_amount=900,
    )

    client = APIClient()
    client.force_authenticate(admin)

    response = client.post(
        f"/api/admin/ledger/{ledger.id}/fail/",
        {"failure_reason": "Bank error"},
        format="json",
    )

    assert response.status_code == 200

    ledger.refresh_from_db()
    assert ledger.status == VendorLedger.STATUS_FAILED
    assert ledger.failure_reason == "Bank error"
