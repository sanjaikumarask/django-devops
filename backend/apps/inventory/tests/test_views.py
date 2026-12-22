import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_admin_inventory_list_requires_authentication():
    """
    Unauthenticated user → 401
    """
    client = APIClient()
    response = client.get("/api/inventory/items/")
    assert response.status_code == 401


@pytest.mark.django_db
def test_admin_inventory_list_requires_admin():
    """
    Authenticated non-admin → 403
    """
    user = User.objects.create_user("u", password="x")
    client = APIClient()
    client.force_authenticate(user)

    response = client.get("/api/inventory/items/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_admin_inventory_list_success():
    admin = User.objects.create_superuser("admin", "a@test.com", "pass")
    client = APIClient()
    client.force_authenticate(admin)

    response = client.get("/api/inventory/items/")
    assert response.status_code == 200
