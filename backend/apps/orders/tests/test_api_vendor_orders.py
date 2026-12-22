import pytest
from decimal import Decimal
from rest_framework.test import APIClient
from rest_framework import status

from apps.orders.models import Order
from apps.orders.models.vendor_order import VendorOrder


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_vendor_order_list_isolated(
    api_client, vendor_user, other_vendor_user
):
    api_client.force_authenticate(user=vendor_user)

    order = Order.objects.create()

    own_vo = VendorOrder.objects.create(
        order=order,
        vendor=vendor_user.vendor,
        subtotal=Decimal("100"),
        commission=Decimal("10"),
        vendor_earning=Decimal("90"),
    )

    VendorOrder.objects.create(
        order=order,
        vendor=other_vendor_user.vendor,
        subtotal=Decimal("999"),
        commission=Decimal("99"),
        vendor_earning=Decimal("900"),
    )

    response = api_client.get("/api/orders/vendor/orders/")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == own_vo.id


@pytest.mark.django_db
def test_vendor_cannot_update_other_vendor_order(
    api_client, vendor_user, other_vendor_user
):
    api_client.force_authenticate(user=vendor_user)

    order = Order.objects.create()

    vo = VendorOrder.objects.create(
        order=order,
        vendor=other_vendor_user.vendor,
        subtotal=Decimal("100"),
        commission=Decimal("10"),
        vendor_earning=Decimal("90"),
    )

    response = api_client.patch(
        f"/api/orders/vendor/orders/{vo.id}/status/",
        {"status": "ACCEPTED"},
        format="json",
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_vendor_valid_status_transitions(
    api_client, vendor_user, mocker
):
    mocker.patch("apps.notifications.utils.get_producer")
    mocker.patch("apps.common.kafka_client.get_producer")
    api_client.force_authenticate(user=vendor_user)

    order = Order.objects.create()

    vo = VendorOrder.objects.create(
        order=order,
        vendor=vendor_user.vendor,
        subtotal=Decimal("100"),
        commission=Decimal("10"),
        vendor_earning=Decimal("90"),
        status=VendorOrder.STATUS_PLACED,
    )

    # PLACED → ACCEPTED
    r1 = api_client.patch(
        f"/api/orders/vendor/orders/{vo.id}/status/",
        {"status": "ACCEPTED"},
        format="json",
    )
    assert r1.status_code == status.HTTP_200_OK

    vo.refresh_from_db()
    assert vo.status == VendorOrder.STATUS_ACCEPTED

    # ACCEPTED → PACKED
    r2 = api_client.patch(
        f"/api/orders/vendor/orders/{vo.id}/status/",
        {"status": "PACKED"},
        format="json",
    )
    assert r2.status_code == status.HTTP_200_OK

    vo.refresh_from_db()
    assert vo.status == VendorOrder.STATUS_PACKED
