import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.vendors.models import Vendor
from apps.products.models import Product

User = get_user_model()


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username="admin",
        email="admin@example.com",
        password="adminpass",
        is_staff=True,
        is_superuser=True,
    )


@pytest.fixture
def auth_admin_client(client, admin_user):
    client.force_authenticate(user=admin_user)
    return client


@pytest.fixture
def vendor(db):
    owner = User.objects.create_user(
        username="vendor",
        email="vendor@example.com",
        password="vendorpass",
    )
    return Vendor.objects.create(
        owner=owner,
        name="Test Vendor",
        email="vendor@example.com",
        phone="9999999999",
        is_active=True,
        is_approved=False,
        is_verified=False,
    )


@pytest.fixture
def product(db, vendor):
    return Product.objects.create(
        vendor=vendor,
        name="Test Product",
        sku="SKU-001",
        price=100,
        is_active=False,
        is_approved=False,
    )

@pytest.fixture
def customer_user(db):
    return User.objects.create_user(
        username="customer",
        email="customer@example.com",
        password="pass1234",
        is_staff=False,
    )

