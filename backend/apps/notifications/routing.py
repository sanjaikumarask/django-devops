from django.urls import path
from .consumers import OrderStatusConsumer, AdminNotificationConsumer, UserNotificationConsumer

websocket_urlpatterns = [
    path("ws/orders/<int:order_id>/", OrderStatusConsumer.as_asgi()),
    path("ws/admin/", AdminNotificationConsumer.as_asgi()),
    path("ws/user/<int:user_id>/", UserNotificationConsumer.as_asgi()),
]
