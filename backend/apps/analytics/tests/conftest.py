import pytest
from decimal import Decimal
from django.utils.timezone import now, timedelta
from django.contrib.auth import get_user_model

from apps.orders.models import Order, OrderItem
from apps.products.models import Product
from apps.vendors.models import Vendor

User = get_user_model()


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username="admin",
        password="admin123",
        is_staff=True,
        is_superuser=True,
    )


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="user1",
        password="pass123",
    )


@pytest.fixture
def vendor_owner(db):
    return User.objects.create_user(
        username="vendor_owner",
        password="pass123",
    )


@pytest.fixture
def vendor(db, vendor_owner):
    return Vendor.objects.create(
        owner=vendor_owner,      # ✅ REQUIRED
        name="Test Vendor",
        is_active=True,
    )


@pytest.fixture
def product(db, vendor):
    return Product.objects.create(
        vendor=vendor,
        sku="SKU-001",
        name="Test Product",
        price=Decimal("100.00"),
        is_active=True,
    )


@pytest.fixture
def paid_order(db, user):
    return Order.objects.create(
        user=user,
        payment_status=Order.PAYMENT_PAID,
        order_status=Order.STATUS_CONFIRMED,
        total_amount=Decimal("100.00"),
        created_at=now(),
    )


@pytest.fixture
def old_paid_order(db, user):
    return Order.objects.create(
        user=user,
        payment_status=Order.PAYMENT_PAID,
        order_status=Order.STATUS_COMPLETED,
        total_amount=Decimal("200.00"),
        created_at=now() - timedelta(days=40),
    )


@pytest.fixture
def order_item(db, paid_order, product):
    return OrderItem.objects.create(
        order=paid_order,
        product=product,
        price=product.price,
        qty=2,
    )
