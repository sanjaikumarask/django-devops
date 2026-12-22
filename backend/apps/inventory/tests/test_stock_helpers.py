import pytest
from django.core.exceptions import ValidationError

from apps.inventory.models import Inventory
from apps.inventory.services.stock import move_available_to_reserved
from apps.products.models import Product
from apps.vendors.models import Vendor
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_move_available_to_reserved_insufficient_stock():
    user = User.objects.create_user(username="u4", password="pass")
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
        sku="SKU-A",
        price=100,
        is_active=True,
        is_approved=True,
    )

    # ✅ Inventory already exists via signal
    inventory = Inventory.objects.get(product=product, vendor=vendor)
    inventory.total_stock = 1
    inventory.save()

    with pytest.raises(ValidationError):
        move_available_to_reserved(inventory=inventory, quantity=2)
