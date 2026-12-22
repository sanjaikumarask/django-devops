import pytest
from apps.inventory.models import Inventory
from apps.products.models import Product
from apps.vendors.models import Vendor
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_inventory_available_stock_zero_when_fully_reserved():
    """
    available_stock must never go negative.
    If total_stock == reserved_stock + sold_stock,
    available_stock must be exactly 0.
    """

    user = User.objects.create_user("u", password="x")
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
        name="Product",
        sku="SKU1",
        price=100,
        is_active=True,
        is_approved=True,
    )

    inventory = Inventory.objects.get(product=product, vendor=vendor)

    inventory.total_stock = 5
    inventory.reserved_stock = 5
    inventory.sold_stock = 0
    inventory.save()

    assert inventory.available_stock == 0
