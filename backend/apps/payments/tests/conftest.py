import pytest
from decimal import Decimal
from django.contrib.auth import get_user_model

from apps.vendors.models import Vendor
from apps.products.models import Product
from apps.orders.models import Order, OrderItem
from apps.payments.services.payment_service import mark_payment_success

User = get_user_model()


@pytest.fixture
def order_with_two_vendors(db):
    # -------------------------
    # USERS
    # -------------------------
    u1 = User.objects.create_user(
        username="vendor1",
        email="v1@test.com",
        password="pass",
    )
    u2 = User.objects.create_user(
        username="vendor2",
        email="v2@test.com",
        password="pass",
    )

    # -------------------------
    # VENDORS
    # -------------------------
    v1 = Vendor.objects.create(
        owner=u1,
        name="Vendor 1",
        is_active=True,
        is_approved=True,
    )
    v2 = Vendor.objects.create(
        owner=u2,
        name="Vendor 2",
        is_active=True,
        is_approved=True,
    )

    # -------------------------
    # PRODUCTS (SKU IS MANDATORY)
    # -------------------------
    p1 = Product.objects.create(
        vendor=v1,
        sku="SKU-V1-001",
        name="Product 1",
        price=Decimal("100.00"),
        is_active=True,
        is_approved=True,
    )

    p2 = Product.objects.create(
        vendor=v2,
        sku="SKU-V2-001",
        name="Product 2",
        price=Decimal("200.00"),
        is_active=True,
        is_approved=True,
    )

    # -------------------------
    # ORDER
    # -------------------------
    order = Order.objects.create(
        user=None,
        total_amount=Decimal("300.00"),
        payment_status="PENDING",
        order_status="CREATED",
    )

    OrderItem.objects.create(
        order=order,
        product=p1,
        qty=1,
        price=p1.price,
    )

    OrderItem.objects.create(
        order=order,
        product=p2,
        qty=1,
        price=p2.price,
    )

    return order


@pytest.fixture
def payment_success(order_with_two_vendors):
    payload = {
        "payment_id": "pay_test_123",
        "order_id": "order_test_123",
        "method": "card",
        "email": "user@test.com",
    }

    return mark_payment_success(
        order_id=order_with_two_vendors.id,
        gateway="razorpay",
        gateway_payment_id=payload["payment_id"],
        gateway_order_id=payload["order_id"],
        method=payload["method"],
        payer_email=payload["email"],
        raw_payload=payload,
    )
