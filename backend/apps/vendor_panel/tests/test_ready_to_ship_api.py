import pytest
from django.urls import reverse

from apps.orders.models import VendorOrder
from .helpers import create_valid_vendor_order


@pytest.mark.django_db
def test_ready_to_ship_vendor_isolation(auth_client, vendor_user):
    create_valid_vendor_order(
        vendor_user.vendor,
        VendorOrder.STATUS_PACKED,
    )

    res = auth_client.get(reverse("vendor-ready-to-ship"))

    assert res.status_code == 200
    assert len(res.json()) == 1
