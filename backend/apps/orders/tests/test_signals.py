import pytest
from decimal import Decimal

from apps.orders.models import Order


@pytest.mark.django_db
def test_order_created_signal_does_not_break_creation():
    order = Order.objects.create(
        total_amount=Decimal("100.00")
    )

    assert order.id is not None

@pytest.mark.django_db
def test_order_created_signal_does_not_modify_fields():
    order = Order.objects.create(
        total_amount=Decimal("100.00"),
        order_status=Order.STATUS_DRAFT,
        payment_status=Order.PAYMENT_PENDING,
    )

    order.refresh_from_db()

    assert order.order_status == Order.STATUS_DRAFT
    assert order.payment_status == Order.PAYMENT_PENDING

@pytest.mark.django_db
def test_order_signal_on_update_has_no_effect():
    order = Order.objects.create(
        total_amount=Decimal("100.00"),
    )

    order.total_amount = Decimal("200.00")
    order.save(update_fields=["total_amount"])

    order.refresh_from_db()
    assert order.total_amount == Decimal("200.00")
