import pytest
from decimal import Decimal
from apps.products.models import Product


@pytest.mark.django_db
def test_product_slug_auto_generated(product):
    assert product.slug == "test-product"


@pytest.mark.django_db
def test_product_fields_and_defaults(product):
    assert product.is_active is True
    assert product.is_approved is True
    assert product.hsn == "9999"
