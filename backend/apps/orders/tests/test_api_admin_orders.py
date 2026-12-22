import pytest
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model

from apps.orders.models import Order

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        username="admin",
        email="admin@test.com",
        password="admin123",
    )


@pytest.fixture
def normal_user(db):
    return User.objects.create_user(
        username="user1",
        email="user@test.com",
        password="user123",
    )


@pytest.mark.django_db
def test_admin_orders_non_admin_forbidden(api_client, normal_user):
    api_client.force_authenticate(user=normal_user)
    response = api_client.get("/api/orders/admin/orders/")
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_admin_orders_list(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    Order.objects.create()
    response = api_client.get("/api/orders/admin/orders/")
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_admin_order_retrieve(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    order = Order.objects.create()
    response = api_client.get(f"/api/orders/admin/orders/{order.id}/")
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_admin_order_retrieve_not_found(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    response = api_client.get("/api/orders/admin/orders/9999/")
    assert response.status_code == status.HTTP_404_NOT_FOUND
