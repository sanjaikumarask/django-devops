# apps/common/realtime.py
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync


def push_order_update(order_id: int, payload: dict):
    """
    Synchronous helper usable from normal sync worker code.
    payload should be JSON-serializable (dict).
    """
    channel_layer = get_channel_layer()
    group = f"order_{order_id}"
    async_to_sync(channel_layer.group_send)(
        group,
        {
            "type": "order_update",
            "data": payload,
        },
    )

def push_admin_notification(payload: dict):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "admin_notifications",
        {
            "type": "notify",
            "data": payload,
        },
    )

def push_user_notification(user_id: int, payload: dict):
    channel_layer = get_channel_layer()
    group = f"user_{user_id}"
    async_to_sync(channel_layer.group_send)(
        group,
        {
            "type": "notify_user",
            "data": payload,
        },
    )
