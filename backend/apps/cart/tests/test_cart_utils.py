import json
import pytest
from decimal import Decimal

from apps.cart.utils import RedisCart


@pytest.mark.django_db
def test_cart_add_new_item(redis_mock, product):
    cart = RedisCart("guest-1")

    item = cart.add(
        sku=product.sku,
        qty=2,
        vendor_id=product.vendor_id,
    )

    assert item["sku"] == product.sku
    assert item["qty"] == 2
    assert item["price"] == str(product.price)

    redis_mock.hset.assert_called_once()


@pytest.mark.django_db
def test_cart_add_existing_item(redis_mock, product):
    existing = {
        "sku": product.sku,
        "qty": 1,
        "price": "100.00",
        "vendor_id": product.vendor_id,
        "product_id": product.id,
        "name": product.name,
        "image_url": None,
    }
    redis_mock.hget.return_value = json.dumps(existing)

    cart = RedisCart("guest-1")
    item = cart.add(
        sku=product.sku,
        qty=2,
        vendor_id=product.vendor_id,
    )

    assert item["qty"] == 3


@pytest.mark.django_db
def test_cart_list_restores_decimal(redis_mock):
    redis_mock.hgetall.return_value = {
        "SKU-1": json.dumps({
            "sku": "SKU-1",
            "qty": 2,
            "price": "100.00",
            "vendor_id": 1,
            "product_id": 1,
            "name": "P",
            "image_url": None,
        })
    }

    cart = RedisCart("guest-1")
    items = cart.list()

    assert isinstance(items["SKU-1"]["price"], Decimal)
    assert items["SKU-1"]["price"] == Decimal("100.00")


@pytest.mark.django_db
def test_cart_update_qty_zero_removes(redis_mock):
    cart = RedisCart("guest-1")
    cart.update("SKU-1", 0)

    redis_mock.hdel.assert_called_once()


@pytest.mark.django_db
def test_cart_clear(redis_mock):
    cart = RedisCart("guest-1")
    cart.clear()

    redis_mock.delete.assert_called_once()
