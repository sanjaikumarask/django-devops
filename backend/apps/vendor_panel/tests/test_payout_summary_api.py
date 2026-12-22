import pytest
from decimal import Decimal
from django.urls import reverse
from django.contrib.auth import get_user_model

from apps.vendors.models import Vendor
from .helpers import create_valid_vendor_payout


@pytest.mark.django_db
def test_payout_summary_vendor_isolated(auth_client, vendor_user):
    User = get_user_model()

    other_user = User.objects.create_user(
        username="other",
        email="other@test.com",
        password="pass1234",
    )
    other_vendor = Vendor.objects.create(
        owner=other_user,
        name="Other Vendor",
    )

    # OTHER vendor payout (must be ignored)
    create_valid_vendor_payout(
        vendor=other_vendor,
        gross=Decimal("999.00"),
        commission=Decimal("99.00"),
    )

    # THIS vendor payout
    create_valid_vendor_payout(
        vendor=vendor_user.vendor,
        gross=Decimal("100.00"),
        commission=Decimal("10.00"),
    )

    res = auth_client.get(reverse("vendor-payout-summary"))

    assert res.status_code == 200
    data = res.json()

    assert data["pending_amount"] == "90.00"
