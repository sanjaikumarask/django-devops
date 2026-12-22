import pytest
from django.contrib.auth import get_user_model

from apps.inventory.models import Inventory
from apps.products.models import Product
from apps.vendors.models import Vendor

User = get_user_model()


@pytest.mark.django_db
def test_inventory_created_on_product_create():
    user = User.objects.create_user("u", password="x")

    vendor = Vendor.objects.create(
        owner=user,
        name="V",
        email="v@test.com",
        phone="9999999999",
        is_active=True,
        is_approved=True,
        is_verified=True,
    )

    product = Product.objects.create(
        vendor=vendor,
        name="P",
        sku="SKU_SIGNAL",
        price=100,
        is_active=True,
        is_approved=True,
    )

    inventory = Inventory.objects.get(product=product, vendor=vendor)
    assert inventory.total_stock == 0
