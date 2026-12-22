from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from django.contrib.auth import get_user_model
from apps.orders.models import Order
from apps.products.models import Product

User = get_user_model()

class SystemHealthAPI(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        last_order = Order.objects.order_by("-created_at").first()
        last_time = last_order.created_at if last_order else None

        return Response({
            "total_users": User.objects.count(),
            "total_orders": Order.objects.count(),
            "total_products": Product.objects.count(),
            "last_order_time": last_time,
        })
