import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

from apps.orders.models import Order, VendorOrder
from apps.shipping.models import Shipment
from apps.vendors.models import Vendor

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email="admin@example.com",
        username="admin",
        password="adminpass",
    )


@pytest.fixture
def vendor_user(db):
    user = User.objects.create_user(
        email="vendor@example.com",
        username="vendor",
        password="vendorpass",
    )

    vendor = Vendor.objects.create(
        owner=user,
        name="Test Vendor",
        email="vendor@test.com",
        phone="9999999999",
        is_active=True,
        is_approved=True,
        pickup_location_code="PK01",  # shipping-ready
    )

    return vendor


@pytest.fixture
def packed_vendor_order(db, vendor_user):
    customer = User.objects.create_user(
        email="customer@example.com",
        username="customer",
        password="custpass",
    )

    # ✅ ORDER MUST BE CONFIRMED IF PAID
    order = Order.objects.create(
        user=customer,
        total_amount=100,
        payment_status=Order.PAYMENT_PAID,
        order_status=Order.STATUS_CONFIRMED,
    )

    vendor_order = VendorOrder.objects.create(
        order=order,
        vendor=vendor_user,
        status=VendorOrder.STATUS_PACKED,
        subtotal=100,
        commission=10,
        vendor_earning=90,
    )

    return vendor_order
