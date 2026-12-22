import pytest
from django.urls import reverse
from decimal import Decimal

from apps.orders.models import VendorOrder, Order


@pytest.mark.django_db
def create_valid_vendor_order(vendor):
    """
    Create the MINIMUM valid Order + VendorOrder
    without inventing fields that do not exist.
    """

    order = Order.objects.create(
        total_amount=Decimal("100.00"),
    )

    return VendorOrder.objects.create(
        vendor=vendor,
        order=order,
        status=VendorOrder.STATUS_PLACED,
        subtotal=Decimal("100.00"),
        commission=Decimal("10.00"),
        vendor_earning=Decimal("90.00"),
    )


@pytest.mark.django_db
def test_vendor_cannot_set_delivered_status(auth_client, vendor_user):
    vendor_order = create_valid_vendor_order(vendor_user.vendor)

    res = auth_client.patch(
        reverse("vendor-order-detail", args=[vendor_order.id]),
        {"status": VendorOrder.STATUS_DELIVERED},
        format="json",
    )

    assert res.status_code == 400


@pytest.mark.django_db
def test_invalid_status_transition_blocked(auth_client, vendor_user):
    vendor_order = create_valid_vendor_order(vendor_user.vendor)

    res = auth_client.patch(
        reverse("vendor-order-detail", args=[vendor_order.id]),
        {"status": "INVALID"},
        format="json",
    )

    assert res.status_code == 400
