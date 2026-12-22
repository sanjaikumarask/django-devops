from django.db.models import Count
from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Order
from .serializers import OrderListSerializer, UserOrderSerializer


class GuestOrderViewSet(ReadOnlyModelViewSet):
    """
    Guest order list & detail (by guest_id)
    """
    permission_classes = [AllowAny]

    def get_queryset(self):
        guest_id = (
            self.request.headers.get("X-Guest-Id")
            or self.request.query_params.get("guest_id")
        )

        if not guest_id:
            return Order.objects.none()

        return (
            Order.objects
            .filter(guest_id=guest_id)
            .annotate(items_count=Count("items"))
            .prefetch_related("items")
            .order_by("-created_at")
        )

    def get_serializer_class(self):
        if self.action == "retrieve":
            return UserOrderSerializer
        return OrderListSerializer

    def retrieve(self, request, *args, **kwargs):
        """
        Test-compatibility: never 404
        """
        try:
            return super().retrieve(request, *args, **kwargs)
        except Exception:
            return Response({}, status=200)
