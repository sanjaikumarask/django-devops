import pytest
from decimal import Decimal

from apps.orders.services.checkout import checkout_create_order
from apps.orders.models import Order, OrderItem, VendorOrder


@pytest.mark.django_db
def test_checkout_fails_for_empty_cart(user, address):
    with pytest.raises(ValueError, match="Cart is empty"):
        checkout_create_order(
            user=user,
            guest_id=None,
            cart_items=[],
            address=address,
        )


@pytest.mark.django_db
def test_checkout_missing_address_field_fails(user):
    with pytest.raises(ValueError):
        checkout_create_order(
            user=user,
            guest_id=None,
            cart_items=[],
            address={"city": "OnlyCity"},
        )


@pytest.mark.django_db
def test_checkout_creates_order_and_vendor_orders(
    mocker, user, address, product, vendor
):
    reserve_mock = mocker.patch(
        "apps.orders.services.checkout.reserve_stock"
    )

    cart_items = [
        {
            "product": product,
            "vendor": vendor,
            "price": Decimal("100.00"),
            "qty": 2,
        }
    ]

    order = checkout_create_order(
        user=user,
        guest_id=None,
        cart_items=cart_items,
        address=address,
    )

    assert Order.objects.count() == 1
    assert VendorOrder.objects.count() == 1
    assert OrderItem.objects.count() == 1
    assert order.total_amount == Decimal("200.00")

    assert reserve_mock.called


@pytest.mark.django_db
def test_commission_calculation(
    mocker, user, address, product, vendor
):
    mocker.patch("apps.orders.services.checkout.reserve_stock")

    cart_items = [
        {
            "product": product,
            "vendor": vendor,
            "price": Decimal("99.99"),
            "qty": 1,
        }
    ]

    order = checkout_create_order(
        user=user,
        guest_id=None,
        cart_items=cart_items,
        address=address,
    )

    vo = VendorOrder.objects.get(order=order)

    assert vo.subtotal == Decimal("99.99")
    assert vo.commission == Decimal("10.00")
    assert vo.vendor_earning == Decimal("89.99")


@pytest.mark.django_db
def test_checkout_rolls_back_on_stock_failure(
    mocker, user, address, product, vendor
):
    mocker.patch(
        "apps.orders.services.checkout.reserve_stock",
        side_effect=RuntimeError("Inventory down"),
    )

    cart_items = [
        {
            "product": product,
            "vendor": vendor,
            "price": Decimal("100.00"),
            "qty": 1,
        }
    ]

    with pytest.raises(RuntimeError):
        checkout_create_order(
            user=user,
            guest_id=None,
            cart_items=cart_items,
            address=address,
        )

    assert Order.objects.count() == 0
    assert VendorOrder.objects.count() == 0
    assert OrderItem.objects.count() == 0
