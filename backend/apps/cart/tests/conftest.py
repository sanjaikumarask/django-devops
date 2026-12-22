import json
import pytest
from decimal import Decimal
from unittest.mock import MagicMock

from django.contrib.auth import get_user_model

from apps.products.models import Product
from apps.vendors.models import Vendor
from apps.inventory.models import Inventory

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="u1",
        email="u1@test.com",
        password="pass1234",
    )


@pytest.fixture
def vendor(db):
    owner = User.objects.create_user(
        username="vendor",
        email="v@test.com",
        password="pass1234",
    )
    return Vendor.objects.create(
        owner=owner,
        name="Vendor 1",
        email="v@test.com",
        phone="9999999999",
        is_active=True,
        is_approved=True,
        is_verified=True,
    )


@pytest.fixture
def product(db, vendor):
    return Product.objects.create(
        vendor=vendor,
        name="Product 1",
        sku="SKU-1",
        price=Decimal("100.00"),
        is_active=True,
        is_approved=True,
    )


@pytest.fixture
def inventory(db, product, vendor):
    inventory, _ = Inventory.objects.get_or_create(
        product=product,
        vendor=vendor,
        defaults={
            "total_stock": 10,
            "reserved_stock": 0,
            "sold_stock": 0,
        },
    )
    return inventory


@pytest.fixture
def redis_mock(mocker):
    r = MagicMock()
    r.hget.return_value = None
    r.hgetall.return_value = {}
    mocker.patch(
        "apps.cart.utils.get_redis_connection",
        return_value=r,
    )
    return r
