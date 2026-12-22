from django.db.models import Sum, Count, Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.vendor_panel.permissions import IsVendorUser
from apps.payments.models import SettlementBatch


class VendorPayoutHistoryAPI(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]

    def get(self, request):
        vendor = request.user.vendor

        settlements = (
            SettlementBatch.objects
            .filter(vendor_payouts__vendor=vendor)
            .distinct()
            .annotate(
                vendor_total_amount=Sum(
                    "vendor_payouts__net_amount",
                    filter=Q(vendor_payouts__vendor=vendor),
                ),
                payouts_count=Count(
                    "vendor_payouts",
                    filter=Q(vendor_payouts__vendor=vendor),
                    distinct=True,
                ),
            )
            .order_by("-created_at")
        )

        data = [
            {
                "settlement_id": s.id,
                "period": {
                    "start": s.period_start,
                    "end": s.period_end,
                },
                "total_amount": f"{(s.vendor_total_amount or 0):.2f}",
                "status": s.status,
                "executed_at": s.executed_at,
                "payouts_count": s.payouts_count,
            }
            for s in settlements
        ]

        return Response(data)
