import pytest
from decimal import Decimal
from django.contrib.auth import get_user_model

from apps.vendors.models import Vendor
from apps.products.models import Product

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="user1",
        email="user@test.com",
        password="pass123",
    )


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        username="admin",
        email="admin@test.com",
        password="admin123",
    )


@pytest.fixture
def vendor_user(db):
    user = User.objects.create_user(
        username="vendor_user",
        email="vendor@test.com",
        password="vendor123",
    )
    vendor = Vendor.objects.create(
        owner=user,
        name="Vendor A",
    )
    user.vendor = vendor
    user.save()
    return user


@pytest.fixture
def other_vendor_user(db):
    user = User.objects.create_user(
        username="vendor_user_2",
        email="vendor2@test.com",
        password="vendor123",
    )
    vendor = Vendor.objects.create(
        owner=user,
        name="Vendor B",
    )
    user.vendor = vendor
    user.save()
    return user


@pytest.fixture
def vendor(vendor_user):
    return vendor_user.vendor


@pytest.fixture
def product(db, vendor):
    return Product.objects.create(
        vendor=vendor,
        name="Test Product",
        sku="SKU-1",
        price=Decimal("100.00"),
    )


@pytest.fixture
def address():
    return {
        "first_name": "John",
        "phone": "9876543210",
        "address_line1": "Street",
        "city": "City",
        "state": "State",
        "pincode": "600001",
    }
