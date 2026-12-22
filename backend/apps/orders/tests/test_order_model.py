import pytest
from decimal import Decimal
from apps.orders.models import Order


@pytest.mark.django_db
def test_order_default_state():
    order = Order.objects.create()
    assert order.order_status == Order.STATUS_DRAFT
    assert order.payment_status == Order.PAYMENT_PENDING
    assert order.delivery_status == Order.DELIVERY_NOT_SHIPPED


@pytest.mark.django_db
def test_order_can_transition_to():
    order = Order.objects.create(order_status=Order.STATUS_DRAFT)
    assert order.can_transition_to(Order.STATUS_CREATED) is True
    assert order.can_transition_to(Order.STATUS_COMPLETED) is False


@pytest.mark.django_db
def test_paid_order_cannot_be_draft():
    order = Order(
        order_status=Order.STATUS_DRAFT,
        payment_status=Order.PAYMENT_PAID,
        total_amount=Decimal("100.00"),
    )

    with pytest.raises(ValueError):
        order.save()


@pytest.mark.django_db
def test_paid_order_can_be_confirmed():
    order = Order(
        order_status=Order.STATUS_CONFIRMED,
        payment_status=Order.PAYMENT_PAID,
        total_amount=Decimal("100.00"),
    )
    order.save()
    assert order.is_paid is True


@pytest.mark.django_db
def test_order_helpers():
    order = Order.objects.create(
        order_status=Order.STATUS_COMPLETED,
        payment_status=Order.PAYMENT_PAID,
    )
    assert order.is_paid is True
    assert order.is_completed is True
