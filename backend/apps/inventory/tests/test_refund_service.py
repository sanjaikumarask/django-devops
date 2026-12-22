import pytest
from django.core.exceptions import ValidationError
from django.utils.timezone import now

from apps.inventory.services.refund import refund_order
from apps.inventory.models import Inventory, InventoryReservation
from apps.products.models import Product
from apps.vendors.models import Vendor
from apps.orders.models import Order
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_refund_order_success():
    user = User.objects.create_user(username="u3", password="pass")

    vendor = Vendor.objects.create(
        owner=user,
        name="Vendor",
        email="v@test.com",
        phone="9999999999",
        is_active=True,
        is_approved=True,
        is_verified=True,
    )

    product = Product.objects.create(
        vendor=vendor,
        name="P",
        sku="SKU-Z",
        price=100,
        is_active=True,
        is_approved=True,
    )

    inventory = Inventory.objects.get(product=product, vendor=vendor)
    inventory.total_stock = 5
    inventory.sold_stock = 3
    inventory.save()

    order = Order.objects.create(
        id=20,
        payment_status=Order.PAYMENT_PAID,
        order_status=Order.STATUS_COMPLETED,  # ✅ REQUIRED
        total_amount=300,
    )

    InventoryReservation.objects.create(
        inventory=inventory,
        order_id="20",
        quantity=3,
        status=InventoryReservation.STATUS_SOLD,
        expires_at=now(),
    )

    refund_order(order=order)

    inventory.refresh_from_db()
    order.refresh_from_db()

    assert inventory.sold_stock == 0
    assert order.payment_status == Order.PAYMENT_REFUNDED


@pytest.mark.django_db
def test_refund_unpaid_order_blocked():
    order = Order.objects.create(
        id=21,
        payment_status=Order.PAYMENT_PENDING,
        order_status=Order.STATUS_CREATED,
        total_amount=100,
    )

    with pytest.raises(ValidationError):
        refund_order(order=order)
