# apps/orders/api_me.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.authentication import JWTAuthentication

from .serializers import UserOrderSerializer
from .models import Order


class OrderMeAPI(APIView):
    """
    Returns order history for:
      - Logged-in user (user_id)
      - Guest checkout (guest_id from query param)
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]   # <-- Important

    def get(self, request):
        user = request.user if request.user.is_authenticated else None
        guest_id = request.query_params.get("guest_id")

        # Case 1: Logged-in user
        if user:
            orders = Order.objects.filter(user=user).order_by("-created_at")
            return Response(UserOrderSerializer(orders, many=True).data)

        # Case 2: Guest user → query by guest_id
        if guest_id:
            orders = Order.objects.filter(guest_id=guest_id).order_by("-created_at")
            return Response(UserOrderSerializer(orders, many=True).data)

        return Response({"detail": "Authentication or guest_id required"}, status=400)
# apps/orders/api.py
from rest_framework import viewsets, permissions
from rest_framework.response import Response

from .models import Order
from .serializers import OrderListSerializer, OrderDetailSerializer


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Order.objects.all().order_by("-id")
    permission_classes = [permissions.IsAdminUser]

    def list(self, request):
        return Response(OrderListSerializer(self.queryset, many=True).data)

    def retrieve(self, request, pk=None):
        try:
            order = Order.objects.get(id=pk)
        except Order.DoesNotExist:
            return Response({"detail": "Order not found"}, status=404)

        return Response(OrderDetailSerializer(order).data)
