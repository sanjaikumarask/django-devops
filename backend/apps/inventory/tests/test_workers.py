import pytest
from unittest.mock import patch, MagicMock

from apps.inventory.worker_refund import run_inventory_refund_worker


@patch("apps.inventory.worker_refund.get_consumer")
@patch("apps.inventory.worker_refund.refund_order")
def test_refund_worker_handles_message(mock_refund, mock_consumer):
    fake_message = MagicMock()
    fake_message.value = {"order_id": 123}

    mock_consumer.return_value = [fake_message]

    run_inventory_refund_worker()

    mock_refund.assert_called_with(order_id="123")
