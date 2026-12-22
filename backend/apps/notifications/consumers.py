# apps/notifications/consumers.py

import json
from channels.generic.websocket import AsyncWebsocketConsumer


class _SafeGroupConsumer(AsyncWebsocketConsumer):
    async def disconnect(self, close_code):
        if getattr(self, "channel_layer", None) and getattr(self, "group_name", None):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)


# ------------------------------
# 1) ORDER-SPECIFIC STATUS STREAM
# ------------------------------
class OrderStatusConsumer(_SafeGroupConsumer):
    async def connect(self):
        self.order_id = self.scope["url_route"]["kwargs"]["order_id"]
        self.group_name = f"order_{self.order_id}"

        if self.channel_layer:
            await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def order_update(self, event):
        await self.send(text_data=json.dumps(event["data"]))


# ------------------------------
# 2) GLOBAL ADMIN NOTIFICATIONS
# ------------------------------
class AdminNotificationConsumer(_SafeGroupConsumer):
    async def connect(self):
        self.group_name = "admin_notifications"

        if self.channel_layer:
            await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def notify(self, event):
        await self.send(text_data=json.dumps(event["data"]))


# ------------------------------
# 3) USER-SPECIFIC NOTIFICATIONS
# ------------------------------
class UserNotificationConsumer(_SafeGroupConsumer):
    async def connect(self):
        self.user_id = self.scope["url_route"]["kwargs"]["user_id"]
        self.group_name = f"user_{self.user_id}"

        if self.channel_layer:
            await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def notify_user(self, event):
        await self.send(text_data=json.dumps(event["data"]))
