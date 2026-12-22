from django.db import transaction
from django.utils.timezone import now

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework import status

from apps.ledger.models import VendorLedger


class AdminFailVendorPayoutAPI(APIView):
    """
    POST /api/admin/ledger/<int:ledger_id>/fail/
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAdminUser]

    @transaction.atomic
    def post(self, request, ledger_id):
        try:
            ledger = (
                VendorLedger.objects
                .select_for_update()
                .get(id=ledger_id)
            )
        except VendorLedger.DoesNotExist:
            return Response(
                {"detail": "Ledger not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        if ledger.status != VendorLedger.STATUS_PENDING:
            return Response(
                {"detail": "Only pending payouts can be failed"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        reason = request.data.get("failure_reason")
        if not reason:
            return Response(
                {"detail": "failure_reason is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ledger.status = VendorLedger.STATUS_FAILED
        ledger.failure_reason = reason
        ledger.save(update_fields=["status", "failure_reason"])

        return Response(
            {
                "ledger_id": ledger.id,
                "status": ledger.status,
                "failure_reason": ledger.failure_reason,
            },
            status=status.HTTP_200_OK,
        )
