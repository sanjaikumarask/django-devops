import pytest
from decimal import Decimal
from rest_framework.exceptions import ValidationError as DRFValidationError

from apps.orders.serializers import (
    OrderCreateSerializer,
    OrderItemReadSerializer,
    AdminOrderDetailSerializer,
)
from apps.orders.models import Order, OrderItem


@pytest.mark.django_db
def test_order_create_missing_customer_fields():
    serializer = OrderCreateSerializer(
        data={
            "guest_id": "g1",
            "customer_info": {"city": "OnlyCity"},
        }
    )

    assert not serializer.is_valid()


@pytest.mark.django_db
def test_order_item_read_serializer_read_only(product):
    order = Order.objects.create()

    item = OrderItem.objects.create(
        order=order,
        product=product,
        sku=product.sku,
        name=product.name,
        price=product.price,
        qty=1,
    )

    data = OrderItemReadSerializer(item).data
    assert data["product_name"] == product.name


@pytest.mark.django_db
def test_admin_order_detail_serializer():
    order = Order.objects.create(total_amount=Decimal("100.00"))
    data = AdminOrderDetailSerializer(order).data

    assert "items" in data
    assert "vendor_orders" in data
