from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework import status

from apps.ledger.models import VendorLedger


class AdminRetryVendorPayoutAPI(APIView):
    """
    POST /api/admin/ledger/<int:ledger_id>/retry/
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

        if ledger.status != VendorLedger.STATUS_FAILED:
            return Response(
                {"detail": "Only failed payouts can be retried"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ledger.status = VendorLedger.STATUS_PENDING
        ledger.failure_reason = None
        ledger.save(update_fields=["status", "failure_reason"])

        return Response(
            {
                "ledger_id": ledger.id,
                "status": ledger.status,
            },
            status=status.HTTP_200_OK,
        )
