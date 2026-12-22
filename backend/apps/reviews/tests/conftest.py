import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.vendors.models import Vendor
from apps.products.models import Product
from apps.orders.models import Order, OrderItem
from apps.reviews.models import Review

User = get_user_model()


@pytest.fixture
def client():
    return APIClient()


# --------------------
# USERS
# --------------------

@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="user1",
        email="user1@test.com",
        password="pass1234",
    )


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        username="admin",
        email="admin@test.com",
        password="admin1234",
    )


# --------------------
# VENDOR / PRODUCT
# --------------------

@pytest.fixture
def vendor(db, user):
    return Vendor.objects.create(
        owner=user,
        name="Test Vendor",
        is_active=True,
    )


@pytest.fixture
def product(db, vendor):
    return Product.objects.create(
        vendor=vendor,
        name="Test Product",
        price=100,
    )


# --------------------
# ORDERS
# --------------------

@pytest.fixture
def delivered_order(db, user):
    return Order.objects.create(
        user=user,
        delivery_status="DELIVERED",
        total_amount=100,
    )


@pytest.fixture
def pending_order(db, user):
    return Order.objects.create(
        user=user,
        delivery_status="PENDING",
        total_amount=100,
    )


@pytest.fixture
def order_item(db, delivered_order, product):
    return OrderItem.objects.create(
        order=delivered_order,
        product=product,
        sku="SKU-TEST-001",
        name=product.name,
        price=product.price,
        qty=1,                 # ✅ REQUIRED (NOT NULL)
        status="PLACED",       # ✅ REQUIRED in your schema
    )


# --------------------
# REVIEWS
# --------------------

@pytest.fixture
def review(db, user, product, delivered_order, order_item):
    return Review.objects.create(
        user=user,
        product=product,
        order=delivered_order,
        rating=5,
        comment="Good",
    )
