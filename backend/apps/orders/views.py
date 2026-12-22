from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.exceptions import NotAuthenticated, PermissionDenied
from rest_framework.generics import ListAPIView, RetrieveAPIView

from .serializers import (
    OrderCreateSerializer,
    OrderDetailSerializer,
    UserOrderSerializer,
)
from .events import publish_order_created
from .models import Order
from rest_framework_simplejwt.authentication import JWTAuthentication


# ======================================================
# 🛒 CREATE ORDER (GUEST / USER)
# ======================================================
class CreateOrderAPI(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = OrderCreateSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)

        order = serializer.save()
        publish_order_created(order)

        return Response(
            {
                "id": order.id,
                "total_amount": float(order.total_amount),
                "order_status": order.order_status,
                "payment_status": order.payment_status,
                "created_at": order.created_at,
            },
            status=201,
        )


# ======================================================
# 👤 USER ORDERS LIST
# ======================================================
class OrderListAPI(ListAPIView):
    serializer_class = UserOrderSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        user = self.request.user if self.request.user.is_authenticated else None
        guest_id = self.request.query_params.get("guest_id")

        if user:
            return (
                Order.objects
                .filter(user=user)
                .order_by("-created_at")
                .prefetch_related("items")
            )
        
        if guest_id:
            return (
                Order.objects
                .filter(guest_id=guest_id)
                .order_by("-created_at")
                .prefetch_related("items")
            )
        
        return Order.objects.none()


# ======================================================
# 👤 USER ORDER DETAIL
# ======================================================
class UserOrderDetailAPI(RetrieveAPIView):
    serializer_class = UserOrderSerializer
    permission_classes = [AllowAny]

    def get_object(self):
        pk = self.kwargs.get("pk")
        user = self.request.user if self.request.user.is_authenticated else None
        guest_id = (
            self.request.headers.get("X-Guest-Id")
            or self.request.query_params.get("guest_id")
        )

        if user:
            return get_object_or_404(Order, pk=pk, user=user)

        if guest_id:
            return get_object_or_404(Order, pk=pk, guest_id=guest_id)

        order = get_object_or_404(Order, pk=pk)
        if order.user:
            raise NotAuthenticated("Authentication required")

        raise PermissionDenied("Permission denied")


# ======================================================
# 👮 ADMIN ORDER DETAIL
# ======================================================
class OrderDetailAPI(RetrieveAPIView):
    serializer_class = OrderDetailSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return (
            Order.objects
            .all()
            .prefetch_related("items")
        )


# ======================================================
# 📦 ORDER TRACKING (USER / GUEST)
# ======================================================
class OrderTrackingAPI(APIView):
    """
    Public tracking endpoint.
    - Auth users: must own the order (or be staff)
    - Guests: must provide correct guest_id (header OR query)
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]

    def get(self, request, order_id):
        order = get_object_or_404(Order, id=order_id)

        # 🔐 USER ORDER
        if order.user:
            if not request.user.is_authenticated:
                return Response(
                    {"detail": "Authentication required"},
                    status=401,
                )
            if not request.user.is_staff and order.user != request.user:
                return Response(
                    {"detail": "Not allowed"},
                    status=403,
                )

        # 🧾 GUEST ORDER
        else:
            guest_id = (
                request.headers.get("X-GUEST-ID")
                or request.query_params.get("guest_id")
            )
            if not guest_id or guest_id != order.guest_id:
                return Response(
                    {"detail": "Not allowed"},
                    status=403,
                )

        return Response(
            {
                "order_id": order.id,
                "order_status": order.order_status,
                "payment_status": order.payment_status,
                "delivery_status": order.delivery_status,
                "created_at": order.created_at,
            },
            status=200,
        )
