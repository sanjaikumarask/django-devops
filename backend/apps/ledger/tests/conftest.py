import pytest
from decimal import Decimal
from django.contrib.auth import get_user_model

from apps.orders.models import Order
from apps.orders.models.vendor_order import VendorOrder
from apps.vendors.models import Vendor

User = get_user_model()


@pytest.fixture
def vendor_with_vendor_order(db):
    """
    Creates a FULLY VALID:
    User -> Vendor -> Order (PAID + CONFIRMED) -> VendorOrder
    """

    user = User.objects.create_user("vendor", password="x")

    vendor = Vendor.objects.create(
        owner=user,
        name="Vendor",
        email="v@test.com",
        phone="9999999999",
        is_active=True,
        is_verified=True,
        is_approved=True,
    )

    # ✅ VALID paid order
    order = Order.objects.create(
        user=user,
        total_amount=Decimal("1000.00"),
        payment_status=Order.PAYMENT_PAID,
        order_status=Order.STATUS_CONFIRMED,  # 🔑 REQUIRED
    )

    # ✅ VALID vendor order (NO fake fields)
    vendor_order = VendorOrder.objects.create(
        vendor=vendor,
        order=order,
        subtotal=Decimal("1000.00"),
        commission=Decimal("100.00"),
        vendor_earning=Decimal("900.00"),
    )

    return vendor, vendor_order
