from django.db import transaction
from django.utils.timezone import now

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework import status

from apps.ledger.models import VendorLedger


class AdminSettleVendorPayoutAPI(APIView):
    """
    POST /api/admin/ledger/<int:ledger_id>/settle/
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAdminUser]

    @transaction.atomic
    def post(self, request, ledger_id):
        try:
            ledger = (
                VendorLedger.objects
                .select_for_update()
                .select_related("vendor_order")
                .get(id=ledger_id)
            )
        except VendorLedger.DoesNotExist:
            return Response(
                {"detail": "Ledger entry not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        # 🔒 Idempotency
        if ledger.status == VendorLedger.STATUS_SETTLED:
            return Response(
                {
                    "detail": "Ledger already settled",
                    "settled_at": ledger.settled_at,
                },
                status=status.HTTP_409_CONFLICT,
            )

        if ledger.status != VendorLedger.STATUS_PENDING:
            return Response(
                {"detail": "Ledger is not in pending state"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        settlement_reference = request.data.get("settlement_reference")
        if not settlement_reference:
            return Response(
                {"detail": "settlement_reference is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 1️⃣ settle ledger
        ledger.status = VendorLedger.STATUS_SETTLED
        ledger.settlement_reference = settlement_reference
        ledger.settled_at = now()
        ledger.save(update_fields=[
            "status",
            "settlement_reference",
            "settled_at",
        ])

        # 2️⃣ mark vendor order as paid
        vendor_order = ledger.vendor_order
        vendor_order.is_paid = True
        vendor_order.save(update_fields=["is_paid"])

        return Response(
            {
                "ledger_id": ledger.id,
                "vendor_id": ledger.vendor_id,
                "vendor_order_id": vendor_order.id,
                "status": ledger.status,
                "is_paid": vendor_order.is_paid,
                "settled_at": ledger.settled_at,
                "reference": ledger.settlement_reference,
            },
            status=status.HTTP_200_OK,
        )
