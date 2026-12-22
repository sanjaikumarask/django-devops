# apps/orders/api_create.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication

from .serializers import OrderCreateSerializer
import apps.common.kafka_client as kafka_client
import logging

logger = logging.getLogger(__name__)


class CreateOrderAPI(APIView):
    authentication_classes = [JWTAuthentication]   # Read JWT if present
    permission_classes = [AllowAny]                # But don't require it (guests allowed)


    def post(self, request):
        serializer = OrderCreateSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)

        try:
            # 🔥 ONLY THIS — serializer handles Redis + checkout
            order = serializer.save()
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 🔔 Kafka + Notifications
        try:
            from apps.notifications.utils import send_notification_event
            
            payload = {
                "order_id": order.id,
                "total_amount": float(order.total_amount),
                "user_id": order.user.id if order.user else None,
                "guest_id": order.guest_id,
                "pipeline": "CREATED",
            }
            
            send_notification_event("order.created", payload)
            
        except Exception as e:
            logger.error(
                "Notification publish failed for order %s: %s",
                order.id,
                e,
            )

        return Response(
            {
                "id": order.id,
                "total_amount": float(order.total_amount),
                "order_status": order.order_status,
                "payment_status": order.payment_status,
                "delivery_status": order.delivery_status,
                "created_at": order.created_at,
            },
            status=status.HTTP_201_CREATED,
        )
