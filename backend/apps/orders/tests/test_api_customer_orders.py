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
def customer_user(db):
    return User.objects.create_user(
        username="customer",
        email="customer@test.com",
        password="cust123",
    )


@pytest.mark.django_db
def test_customer_orders_non_admin_forbidden(api_client, customer_user):
    api_client.force_authenticate(user=customer_user)
    response = api_client.get("/api/orders/customer/1/")
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_customer_orders_customer_not_found(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    response = api_client.get("/api/orders/customer/999/")
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_customer_orders_empty_summary(api_client, admin_user, customer_user):
    api_client.force_authenticate(user=admin_user)
    response = api_client.get(f"/api/orders/customer/{customer_user.id}/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["summary"]["total_orders"] == 0


@pytest.mark.django_db
def test_customer_orders_summary_correct(api_client, admin_user, customer_user):
    api_client.force_authenticate(user=admin_user)
    Order.objects.create(user=customer_user, total_amount=100)
    Order.objects.create(user=customer_user, total_amount=200)

    response = api_client.get(f"/api/orders/customer/{customer_user.id}/")
    assert response.data["summary"]["total_orders"] == 2
    assert response.data["summary"]["total_spent"] == 300


@pytest.mark.django_db
def test_customer_orders_ordering(api_client, admin_user, customer_user):
    api_client.force_authenticate(user=admin_user)
    o1 = Order.objects.create(user=customer_user)
    o2 = Order.objects.create(user=customer_user)

    response = api_client.get(f"/api/orders/customer/{customer_user.id}/")
    assert response.data["orders"][0]["id"] == o2.id
