from django.db.models import Sum
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from apps.ledger.models import VendorLedger
from apps.vendors.models import Vendor


class VendorEarningsAPI(APIView):
    """
    GET /api/ledger/vendor/earnings/

    Vendor earnings & payout summary
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            vendor = Vendor.objects.get(owner=request.user)
        except Vendor.DoesNotExist:
            return Response(
                {"detail": "Vendor account not found"},
                status=status.HTTP_403_FORBIDDEN,
            )

        qs = VendorLedger.objects.filter(vendor=vendor)

        # ✅ business-correct meaning
        total_earned = qs.filter(
            status__in=[
                VendorLedger.STATUS_PENDING,
                VendorLedger.STATUS_SETTLED,
            ]
        ).aggregate(
            total=Sum("net_amount")
        )["total"] or 0

        pending_payout = qs.filter(
            status=VendorLedger.STATUS_PENDING
        ).aggregate(
            total=Sum("net_amount")
        )["total"] or 0

        settled_amount = qs.filter(
            status=VendorLedger.STATUS_SETTLED
        ).aggregate(
            total=Sum("net_amount")
        )["total"] or 0

        # immutable history
        entries = qs.select_related("vendor_order").values(
            "id",
            "vendor_order_id",
            "gross_amount",
            "commission_amount",
            "net_amount",
            "status",
            "created_at",
            "settled_at",
        ).order_by("-created_at")

        return Response({
            "total_earned": total_earned,
            "pending_payout": pending_payout,
            "settled_amount": settled_amount,
            "ledger": list(entries),
        })
