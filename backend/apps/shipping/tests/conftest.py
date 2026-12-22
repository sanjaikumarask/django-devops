import pytest
from django.contrib.auth import get_user_model

from apps.vendors.models import Vendor
from apps.orders.models import Order, VendorOrder
from apps.shipping.models import Shipment

User = get_user_model()


@pytest.fixture
def vendor_owner(db):
    return User.objects.create_user(
        username="vendor_owner",
        password="pass",
    )


@pytest.fixture
def vendor(db, vendor_owner):
    return Vendor.objects.create(
        owner=vendor_owner,          # 🔥 REQUIRED
        name="Vendor",
        slug="vendor",
        email="vendor@test.com",
        phone="9999999999",
        pickup_location_code="PICKUP",
        is_active=True,
    )


@pytest.fixture
def vendor_order_packed(db, vendor):
    order = Order.objects.create(
        payment_status=Order.PAYMENT_PAID,
        order_status=Order.STATUS_CONFIRMED,
        customer_info={},
    )

    return VendorOrder.objects.create(
        order=order,
        vendor=vendor,
        status=VendorOrder.STATUS_PACKED,
        subtotal=100,
        commission=10,
        vendor_earning=90,
    )


@pytest.fixture
def shipment_created(db, vendor_order_packed):
    return Shipment.objects.create(
        vendor_order=vendor_order_packed,
        status=Shipment.STATUS_CREATED,
    )


@pytest.fixture
def shipment_requested(db, shipment_created):
    shipment_created.transition_to(Shipment.STATUS_REQUESTED)
    shipment_created.refresh_from_db()
    return shipment_created


@pytest.fixture
def shipment_shipped(db, shipment_requested):
    shipment_requested.transition_to(Shipment.STATUS_SHIPPED)
    shipment_requested.refresh_from_db()
    return shipment_requested
