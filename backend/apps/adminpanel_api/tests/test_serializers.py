import pytest
from decimal import Decimal
from django.utils import timezone
from django.contrib.auth import get_user_model

from apps.orders.models import Order, OrderItem
from apps.orders.models.vendor_order import VendorOrder
from apps.products.models import Product
from apps.vendors.models import Vendor
from apps.shipping.models import Shipment

from apps.adminpanel_api.serializers import (
    AdminCustomerSerializer,
    AdminProductSerializer,
    AdminOrderListSerializer,
    AdminOrderDetailSerializer,
)

User = get_user_model()


# ======================================================
# FIXTURES
# ======================================================

@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="customer",
        email="customer@example.com",
        password="pass1234",
    )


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
        email="vendor@test.com",
        phone="9999999999",
        is_active=True,
        is_approved=True,
        is_verified=True,
    )


@pytest.fixture
def product(db, vendor):
    return Product.objects.create(
        vendor=vendor,
        name="Test Product",
        sku="SKU-001",
        price=Decimal("250.00"),
        is_active=True,
        is_approved=True,
    )


@pytest.fixture
def order(db, user):
    return Order.objects.create(
        user=user,
        total_amount=Decimal("500.00"),
        payment_status=Order.PAYMENT_PAID,
        order_status=Order.STATUS_CONFIRMED,
        created_at=timezone.now(),
    )


@pytest.fixture
def order_item(db, order, product):
    return OrderItem.objects.create(
        order=order,
        product=product,
        price=Decimal("250.00"),
        qty=2,
    )


@pytest.fixture
def vendor_order(db, order, vendor):
    return VendorOrder.objects.create(
        order=order,
        vendor=vendor,
        status=VendorOrder.STATUS_PACKED,
        subtotal=Decimal("500.00"),
        commission=Decimal("50.00"),
        vendor_earning=Decimal("450.00"),
        is_paid=False,
    )


@pytest.fixture
def shipment(db, vendor_order):
    return Shipment.objects.create(
        vendor_order=vendor_order,
        status=Shipment.STATUS_CREATED,
    )


# ======================================================
# ADMIN CUSTOMER SERIALIZER
# ======================================================

@pytest.mark.django_db
def test_admin_customer_serializer(user):
    user.total_orders = 3
    user.total_spent = Decimal("1500.00")
    user.last_order_at = timezone.now()

    data = AdminCustomerSerializer(user).data

    assert data["email"] == user.email
    assert data["total_orders"] == 3
    assert str(data["total_spent"]) == "1500.00"
    assert data["last_order_at"] is not None


# ======================================================
# ADMIN PRODUCT SERIALIZER
# ======================================================

@pytest.mark.django_db
def test_admin_product_serializer(product, vendor):
    data = AdminProductSerializer(product).data

    assert data["name"] == "Test Product"
    assert data["sku"] == "SKU-001"
    assert data["vendor"] == vendor.name
    assert data["is_active"] is True
    assert data["is_approved"] is True


@pytest.mark.django_db
def test_admin_product_serializer_with_vendor(vendor):
    product = Product.objects.create(
        vendor=vendor,
        name="Another Product",
        sku="SKU-TEST",
        price=Decimal("100.00"),
        is_active=True,
        is_approved=False,
    )

    data = AdminProductSerializer(product).data
    assert data["vendor"] == vendor.name


# ======================================================
# ADMIN ORDER LIST SERIALIZER
# ======================================================

@pytest.mark.django_db
def test_admin_order_list_serializer(order):
    order.items_count = 2

    data = AdminOrderListSerializer(order).data

    assert data["id"] == order.id
    assert data["total_amount"] == "500.00"
    assert data["order_status"] == Order.STATUS_CONFIRMED
    assert data["payment_status"] == Order.PAYMENT_PAID
    assert data["items_count"] == 2
    assert data["user_email"] == order.user.email


@pytest.mark.django_db
def test_admin_order_list_serializer_guest_order():
    order = Order.objects.create(
        guest_id="guest-123",
        total_amount=Decimal("300.00"),
        payment_status=Order.PAYMENT_PENDING,
        order_status=Order.STATUS_CREATED,
    )

    data = AdminOrderListSerializer(order).data
    assert data["guest_id"] == "guest-123"
