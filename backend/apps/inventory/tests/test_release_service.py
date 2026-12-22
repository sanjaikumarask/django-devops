import pytest
from django.utils.timezone import now

from apps.inventory.services.release import release_order_reservations
from apps.inventory.models import Inventory, InventoryReservation
from apps.products.models import Product
from apps.vendors.models import Vendor
from apps.orders.models import Order
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_release_order_reservations_success():
    user = User.objects.create_user(username="u1", password="pass")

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
        sku="SKU-X",
        price=100,
        is_active=True,
        is_approved=True,
    )

    inventory = Inventory.objects.get(product=product, vendor=vendor)
    inventory.total_stock = 5
    inventory.reserved_stock = 5
    inventory.save()

    order = Order.objects.create(
        id=30,
        payment_status=Order.PAYMENT_PENDING,
        order_status=Order.STATUS_CREATED,
        total_amount=500,
    )

    InventoryReservation.objects.create(
        inventory=inventory,
        order_id="30",
        quantity=5,
        status=InventoryReservation.STATUS_RESERVED,
        expires_at=now(),
    )

    release_order_reservations(order_id=30)

    inventory.refresh_from_db()
    order.refresh_from_db()

    assert inventory.reserved_stock == 0
    assert order.order_status == Order.STATUS_CANCELLED
