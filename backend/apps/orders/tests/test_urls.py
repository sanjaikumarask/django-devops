import pytest
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model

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


@pytest.mark.django_db
def test_checkout_create_url_exists(api_client):
    response = api_client.post(
        "/api/orders/create/",
        data={},
        format="json",
    )
    assert response.status_code != status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_guest_orders_list_url(api_client):
    response = api_client.get("/api/orders/guest/")
    assert response.status_code != status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_guest_orders_detail_url(api_client):
    response = api_client.get("/api/orders/guest/1/")
    assert response.status_code != status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_order_me_url(api_client):
    response = api_client.get("/api/orders/me/")
    assert response.status_code != status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_customer_orders_url(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    response = api_client.get("/api/orders/customer/1/")
    assert response.status_code != status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_admin_metrics_url(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    response = api_client.get("/api/orders/admin/metrics/")
    assert response.status_code != status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_admin_orders_list_url(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    response = api_client.get("/api/orders/admin/orders/")
    assert response.status_code != status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_admin_orders_detail_url(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    response = api_client.get("/api/orders/admin/orders/1/")
    assert response.status_code != status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_vendor_orders_list_url(api_client):
    response = api_client.get("/api/orders/vendor/orders/")
    assert response.status_code != status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_vendor_order_status_url(api_client):
    response = api_client.patch(
        "/api/orders/vendor/orders/1/status/",
        {},
        format="json",
    )
    assert response.status_code != status.HTTP_404_NOT_FOUND
