import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

from apps.ledger.models import VendorLedger

User = get_user_model()


@pytest.mark.django_db
def test_admin_pending_payouts_list(vendor_with_vendor_order):
    vendor, vendor_order = vendor_with_vendor_order

    admin = User.objects.create_superuser(
        "admin", "a@test.com", "pass"
    )

    VendorLedger.objects.create(
        vendor=vendor,
        vendor_order=vendor_order,
        gross_amount=1000,
        commission_amount=100,
        net_amount=900,
    )

    client = APIClient()
    client.force_authenticate(admin)

    response = client.get("/api/admin/ledger/pending/")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 1
