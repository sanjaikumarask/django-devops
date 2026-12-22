# apps/ledger/api_admin_list.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser

from apps.ledger.models import VendorLedger


class AdminPendingPayoutsAPI(APIView):
    """
    GET /api/admin/ledger/pending/
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        qs = VendorLedger.objects.filter(
            status=VendorLedger.STATUS_PENDING
        ).select_related("vendor", "vendor_order")

        data = [
            {
                "ledger_id": l.id,
                "vendor_id": l.vendor_id,
                "vendor_name": l.vendor.name,
                "vendor_order_id": l.vendor_order_id,
                "gross_amount": l.gross_amount,
                "commission_amount": l.commission_amount,
                "net_amount": l.net_amount,
                "created_at": l.created_at,
            }
            for l in qs
        ]

        return Response(data)


class AdminSettledPayoutsAPI(APIView):
    """
    GET /api/admin/ledger/settled/
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        qs = VendorLedger.objects.filter(
            status=VendorLedger.STATUS_SETTLED
        ).select_related("vendor", "vendor_order")

        data = [
            {
                "ledger_id": l.id,
                "vendor_id": l.vendor_id,
                "vendor_name": l.vendor.name,
                "vendor_order_id": l.vendor_order_id,
                "net_amount": l.net_amount,
                "settlement_reference": l.settlement_reference,
                "settled_at": l.settled_at,
            }
            for l in qs
        ]

        return Response(data)
