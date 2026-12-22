import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

from apps.vendors.models import Vendor

User = get_user_model()


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="user@example.com",
        username="user@example.com",
        password="strongpass",
    )


@pytest.fixture
def vendor_user(db):
    user = User.objects.create_user(
        email="vendor@example.com",
        username="vendor@example.com",
        password="vendorpass",
    )

    Vendor.objects.create(
        owner=user,                     # ✅ FIX
        name="Test Vendor",
        email="vendor@test.com",        # ✅ REQUIRED
        phone="9999999999",             # ✅ REQUIRED
        is_active=True,
        is_approved=True,
        is_verified=True,
    )

    return user


@pytest.mark.django_db
def test_vendor_login_missing_fields(client):
    response = client.post(
        reverse("accounts:vendor-login"),
        {},
        format="json",
    )

    assert response.status_code == 400
    assert response.data["detail"] == "Email and password required"


@pytest.mark.django_db
def test_vendor_login_invalid_credentials(client, user):
    response = client.post(
        reverse("accounts:vendor-login"),
        {
            "email": user.email,
            "password": "wrongpassword",
        },
        format="json",
    )

    assert response.status_code == 401
    assert response.data["detail"] == "Invalid credentials"


@pytest.mark.django_db
def test_vendor_login_non_vendor_user(client, user):
    response = client.post(
        reverse("accounts:vendor-login"),
        {
            "email": user.email,
            "password": "strongpass",
        },
        format="json",
    )

    assert response.status_code == 403
    assert response.data["detail"] == "Not a vendor account"


@pytest.mark.django_db
def test_vendor_login_unapproved_vendor(client):
    user = User.objects.create_user(
        email="pending@example.com",
        username="pending@example.com",
        password="vendorpass",
    )

    Vendor.objects.create(
        owner=user,                     # ✅ FIX
        name="Pending Vendor",
        email="pending@test.com",
        phone="9999999999",
        is_active=False,
        is_approved=False,
        is_verified=False,
    )

    response = client.post(
        reverse("accounts:vendor-login"),
        {
            "email": user.email,
            "password": "vendorpass",
        },
        format="json",
    )

    assert response.status_code == 403
    assert response.data["detail"] == "Vendor not approved"


@pytest.mark.django_db
def test_vendor_login_success(client, vendor_user):
    response = client.post(
        reverse("accounts:vendor-login"),
        {
            "email": vendor_user.email,
            "password": "vendorpass",
        },
        format="json",
    )

    assert response.status_code == 200

    data = response.data
    assert "access" in data
    assert "refresh" in data
    assert data["user"]["email"] == vendor_user.email
    assert data["user"]["role"] == "vendor"
