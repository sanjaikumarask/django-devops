import pytest
from decimal import Decimal
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.vendors.models import Vendor
from apps.products.models import Product, Category

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username="admin",
        password="admin123",
        is_staff=True,
        is_superuser=True,
    )


@pytest.fixture
def normal_user(db):
    return User.objects.create_user(
        username="user",
        password="user123",
    )


@pytest.fixture
def vendor_user(db):
    user = User.objects.create_user(
        username="vendor",
        password="vendor123",
    )
    Vendor.objects.create(
        owner=user,
        name="Test Vendor",
        is_active=True,
        is_approved=True,
    )
    return user


@pytest.fixture
def category(db):
    return Category.objects.create(name="Electronics")


@pytest.fixture
def product(db, vendor_user, category):
    vendor = vendor_user.vendor
    return Product.objects.create(
        vendor=vendor,
        sku="SKU-001",
        name="Test Product",
        price=Decimal("100.00"),
        category=category,
        is_active=True,
        is_approved=True,
    )
