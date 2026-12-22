from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.vendor_panel.permissions import IsVendorUser
from apps.orders.models import VendorOrder
from apps.vendor_panel.serializers.read import VendorOrderReadSerializer


class VendorCompletedOrdersAPI(APIView):
    """
    Vendor view:
    Orders that are completed (DELIVERED).
    Read-only. Final state.
    """

    permission_classes = [IsAuthenticated, IsVendorUser]

    def get(self, request):
        vendor = request.user.vendor

        qs = (
            VendorOrder.objects
            .filter(
                vendor=vendor,
                status=VendorOrder.STATUS_DELIVERED,
            )
            .select_related("order")
            .prefetch_related(
                "items",
                "shipment",
                "shipment__events",
            )
            .order_by("-created_at")
        )

        return Response(
            VendorOrderReadSerializer(qs, many=True).data
        )
