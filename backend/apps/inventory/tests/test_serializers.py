import pytest
from django.contrib.auth import get_user_model

from apps.inventory.models import Inventory, InventoryLog
from apps.inventory.serializers import InventorySerializer, InventoryLogSerializer
from apps.products.models import Product
from apps.vendors.models import Vendor

User = get_user_model()


@pytest.mark.django_db
def test_inventory_serializer_fields():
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
        sku="SKU1",
        price=100,
        is_active=True,
        is_approved=True,
    )

    inventory = Inventory.objects.get(product=product, vendor=vendor)
    inventory.total_stock = 10
    inventory.save()

    data = InventorySerializer(inventory).data

    assert data["sku"] == "SKU1"
    assert data["product_name"] == "P"
    assert data["available_stock"] == 10


@pytest.mark.django_db
def test_inventory_log_serializer():
    user = User.objects.create_user("u2", password="x")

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
        sku="SKU2",
        price=100,
        is_active=True,
        is_approved=True,
    )

    inventory = Inventory.objects.get(product=product, vendor=vendor)

    log = InventoryLog.objects.create(
        inventory=inventory,
        change=5,
        reason="Test",
        updated_by=user,
    )

    data = InventoryLogSerializer(log).data
    assert data["sku"] == "SKU2"
    assert data["change"] == 5
