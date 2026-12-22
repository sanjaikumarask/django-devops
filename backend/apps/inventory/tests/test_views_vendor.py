import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

from apps.inventory.models import Inventory
from apps.products.models import Product
from apps.vendors.models import Vendor

User = get_user_model()


@pytest.mark.django_db
def test_vendor_inventory_update():
    user = User.objects.create_user("v", password="x")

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
        sku="SKU_V",
        price=100,
        is_active=True,
        is_approved=True,
    )

    inventory = Inventory.objects.get(product=product, vendor=vendor)

    client = APIClient()
    client.force_authenticate(user)

    url = f"/api/inventory/vendor/products/{product.id}/inventory/"
    response = client.patch(url, {"total_stock": 10}, format="json")

    inventory.refresh_from_db()

    assert response.status_code == 200
    assert inventory.total_stock == 10
