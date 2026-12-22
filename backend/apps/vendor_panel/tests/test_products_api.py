import pytest
from django.urls import reverse
from apps.products.models import Product, Category


@pytest.mark.django_db
def test_vendor_can_create_product(auth_client):
    category = Category.objects.create(
        name="Electronics",
        slug="electronics",
    )

    payload = {
        "name": "Test Product",
        "sku": "SKU-TEST-001",
        "description": "Test description",
        "price": "100.00",
        "is_active": True,
        "category": category.id,
    }

    res = auth_client.post(
        reverse("vendor-products"),
        payload,
        format="json",
    )

    assert res.status_code == 201
    assert Product.objects.count() == 1
