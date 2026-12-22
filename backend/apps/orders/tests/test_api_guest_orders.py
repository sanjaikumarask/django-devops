import pytest
from decimal import Decimal
from rest_framework import status
from rest_framework.test import APIClient

from apps.orders.models import Order


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_guest_orders_no_guest_id_returns_empty(api_client):
    Order.objects.create(guest_id="g1", total_amount=Decimal("100"))

    response = api_client.get("/api/orders/guest/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data == []


@pytest.mark.django_db
def test_guest_orders_wrong_guest_id(api_client):
    Order.objects.create(guest_id="g1", total_amount=Decimal("100"))

    response = api_client.get("/api/orders/guest/?guest_id=g2")
    assert response.status_code == status.HTTP_200_OK
    assert response.data == []


@pytest.mark.django_db
def test_guest_orders_returns_only_matching(api_client):
    o1 = Order.objects.create(guest_id="g1", total_amount=Decimal("100"))
    Order.objects.create(guest_id="g2", total_amount=Decimal("999"))

    response = api_client.get("/api/orders/guest/?guest_id=g1")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == o1.id


@pytest.mark.django_db
def test_guest_order_detail(api_client):
    order = Order.objects.create(guest_id="g1", total_amount=Decimal("100"))

    response = api_client.get(f"/api/orders/guest/{order.id}/?guest_id=g1")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == order.id
