from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.common.permissions import IsVendor
from apps.orders.models.vendor_order import VendorOrder
from apps.orders.serializers_vendor import VendorOrderSerializer


class VendorOrderListAPI(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsVendor]

    def get(self, request):
        vendor = request.user.vendor

        qs = VendorOrder.objects.filter(vendor=vendor).order_by("-created_at")

        return Response(
            VendorOrderSerializer(qs, many=True).data,
            status=status.HTTP_200_OK,
        )


class VendorOrderStatusUpdateAPI(APIView):
    """
    PATCH /api/vendor/orders/<id>/status/
    Vendor allowed transitions:
    - PLACED → ACCEPTED
    - ACCEPTED → PACKED
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsVendor]

    @transaction.atomic
    def patch(self, request, order_id):
        vendor = request.user.vendor

        vendor_order = (
            VendorOrder.objects
            .select_for_update()
            .filter(id=order_id, vendor=vendor)
            .first()
        )

        if not vendor_order:
            return Response(
                {"detail": "Vendor order not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        if vendor_order.is_terminal:
            return Response(
                {"detail": "Order status is locked"},
                status=status.HTTP_409_CONFLICT,
            )

        new_status = request.data.get("status")
        if not new_status:
            return Response(
                {"detail": "status is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        new_status = new_status.strip().upper()

        if new_status not in {
            VendorOrder.STATUS_ACCEPTED,
            VendorOrder.STATUS_PACKED,
        }:
            return Response(
                {"detail": "Invalid vendor status"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not vendor_order.can_transition_to(new_status):
            return Response(
                {
                    "detail": (
                        f"Invalid transition "
                        f"{vendor_order.status} → {new_status}"
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )

        vendor_order.status = new_status
        vendor_order.save(update_fields=["status"])

        # 🔔 Notify User
        try:
            from apps.notifications.utils import send_notification_event
            send_notification_event("order.status_update", {
                "order_id": vendor_order.order_id,
                "user_id": vendor_order.order.user_id,
                "status": new_status,
                "vendor_id": vendor.id,
            })
        except Exception:
            pass

        return Response(
            VendorOrderSerializer(vendor_order).data,
            status=status.HTTP_200_OK,
        )
