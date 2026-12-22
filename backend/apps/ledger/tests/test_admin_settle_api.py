import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from apps.ledger.models import VendorLedger

User = get_user_model()


@pytest.mark.django_db
def test_admin_settle_vendor_payout_success(vendor_with_vendor_order):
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

    resp = client.post(
        f"/api/admin/ledger/{ledger.id}/settle/",
        {"settlement_reference": "UTR123"},
        format="json",
    )

    assert resp.status_code == 200

    ledger.refresh_from_db()
    vendor_order.refresh_from_db()

    assert ledger.status == VendorLedger.STATUS_SETTLED
    assert vendor_order.is_paid is True
