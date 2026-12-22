import pytest
from decimal import Decimal

from apps.payments.models import Refund
from apps.payments.services.refund_service import create_refund


@pytest.mark.django_db
def test_partial_refund(payment_success, mocker):
    mocker.patch("apps.common.kafka_client.get_producer")
    refund = create_refund(
        payment_id=payment_success.id,
        amount=Decimal("50.00"),
        reason="Customer cancelled",
    )

    assert refund.amount == Decimal("50.00")
    assert Refund.objects.count() == 1
