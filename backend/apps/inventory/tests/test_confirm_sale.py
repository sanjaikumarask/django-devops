import pytest
from django.utils import timezone

from apps.inventory.services.deduction import confirm_sale
from apps.inventory.models import Inventory, InventoryReservation
from apps.products.models import Product
from apps.vendors.models import Vendor
from apps.orders.models import Order
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_confirm_sale_success():
    user = User.objects.create_user(username="u2", password="pass")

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
        sku="SKU-Y",
        price=100,
        is_active=True,
        is_approved=True,
    )

    inventory = Inventory.objects.get(product=product, vendor=vendor)
    inventory.total_stock = 5
    inventory.reserved_stock = 3
    inventory.save()

    order = Order.objects.create(
        id=10,
        payment_status=Order.PAYMENT_PAID,
        order_status=Order.STATUS_CONFIRMED,  # ✅ REQUIRED
        total_amount=300,
    )

    InventoryReservation.objects.create(
        inventory=inventory,
        order_id="10",
        quantity=3,
        status=InventoryReservation.STATUS_RESERVED,
        expires_at=timezone.now(),
    )

    confirm_sale(order_id=10)

    inventory.refresh_from_db()

    assert inventory.reserved_stock == 0
    assert inventory.sold_stock == 3
