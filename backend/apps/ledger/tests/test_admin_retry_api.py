import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

from apps.ledger.models import VendorLedger

User = get_user_model()


@pytest.mark.django_db
def test_admin_retry_failed_payout(vendor_with_vendor_order):
    vendor, vendor_order = vendor_with_vendor_order

    admin = User.objects.create_superuser(
        "admin", "a@test.com", "pass"
    )

    ledger = VendorLedger.objects.create(
        vendor=vendor,
        vendor_order=vendor_order,
        gross_amount=1000,
        commission_amount=100,
        net_amount=900,
        status=VendorLedger.STATUS_FAILED,
        failure_reason="Bank error",
    )

    client = APIClient()
    client.force_authenticate(admin)

    response = client.post(
        f"/api/admin/ledger/{ledger.id}/retry/"
    )

    assert response.status_code == 200

    ledger.refresh_from_db()
    assert ledger.status == VendorLedger.STATUS_PENDING
    assert ledger.failure_reason is None
