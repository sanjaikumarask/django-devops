import pytest
from apps.payments.services.payment_service import mark_payment_success
from apps.payments.models import Payment


@pytest.mark.django_db
def test_payment_success_idempotent(order_with_two_vendors):
    payload = {
        "payment_id": "pay_123",
        "order_id": "order_123",
        "method": "card",
        "email": "user@test.com",
    }

    p1 = mark_payment_success(
        order_id=order_with_two_vendors.id,
        gateway="razorpay",
        payload=payload,
    )

    p2 = mark_payment_success(
        order_id=order_with_two_vendors.id,
        gateway="razorpay",
        payload=payload,
    )

    assert p1.id == p2.id
    assert Payment.objects.count() == 1
