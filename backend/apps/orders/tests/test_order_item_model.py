import pytest
from apps.orders.models import OrderItem, Order
from decimal import Decimal


@pytest.mark.django_db
def test_order_item_defaults():
    order = Order.objects.create()
    item = OrderItem.objects.create(
        order=order,
        sku="SKU-001",
        name="Item",
        price=Decimal("10.00"),
        qty=1,
    )

    assert item.status == OrderItem.ITEM_PLACED
    assert item.qty == 1


@pytest.mark.django_db
def test_order_item_string():
    order = Order.objects.create()
    item = OrderItem.objects.create(
        order=order,
        sku="SKU-002",
        name="Item",
        price=Decimal("10.00"),
        qty=2,
    )

    assert "Item x 2" in str(item)
