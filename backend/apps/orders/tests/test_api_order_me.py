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
def user(db):
    return User.objects.create_user(
        username="user1",
        email="user@test.com",
        password="pass123",
    )


@pytest.mark.django_db
def test_order_me_authenticated_user(api_client, user):
    api_client.force_authenticate(user=user)
    Order.objects.create(user=user)
    response = api_client.get("/api/orders/me/")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1


@pytest.mark.django_db
def test_order_me_user_takes_precedence_over_guest(api_client, user):
    api_client.force_authenticate(user=user)
    Order.objects.create(user=user)
    response = api_client.get("/api/orders/me/?guest_id=xyz")
    assert len(response.data) == 1
