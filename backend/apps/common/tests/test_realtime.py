# apps/common/tests/test_realtime.py

import pytest
from unittest.mock import patch, AsyncMock
from apps.common.realtime import push_order_update


@patch("apps.common.realtime.get_channel_layer")
def test_push_order_update(mock_layer):
    layer = mock_layer.return_value
    layer.group_send = AsyncMock()

    push_order_update(123, {"status": "PAID"})

    layer.group_send.assert_awaited_once_with(
        "order_123",
        {
            "type": "order_update",
            "data": {"status": "PAID"},
        },
    )
