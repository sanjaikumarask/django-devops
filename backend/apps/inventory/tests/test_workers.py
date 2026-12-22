import pytest
from unittest.mock import patch, MagicMock

from apps.inventory.worker_refund import run_inventory_refund_worker
from apps.orders.models import Order


@pytest.mark.django_db
@patch("apps.inventory.worker_refund.get_consumer")
@patch("apps.inventory.worker_refund.refund_order")
def test_refund_worker_handles_message(mock_refund, mock_consumer):
    order = Order.objects.create(
        total_amount=100,
        customer_info={"first_name": "Test"},
    )

    fake_message = MagicMock()
    fake_message.value = {"order_id": order.id}

    mock_consumer.return_value = [fake_message]

    run_inventory_refund_worker()

    mock_refund.assert_called_once_with(order=order)
