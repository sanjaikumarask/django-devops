# backend/apps/realtime/consumers.py
from channels.generic.websocket import AsyncWebsocketConsumer
import json

class AdminNotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        await self.send(json.dumps({"message": "admin ws connected"}))

    async def disconnect(self, close_code):
        pass

    async def receive(self, text_data):
        pass
