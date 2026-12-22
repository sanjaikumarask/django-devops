import csv

from django.http import HttpResponse
from django.db.models import Sum, Count, Q
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from apps.vendor_panel.permissions import IsVendorUser
from apps.payments.models import SettlementBatch


class VendorPayoutCSVExportAPI(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]

    def get(self, request):
        vendor = request.user.vendor

        settlements = (
            SettlementBatch.objects
            .filter(vendor_payouts__vendor=vendor)
            .annotate(
                vendor_total=Sum(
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

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = (
            'attachment; filename="vendor_payouts.csv"'
        )

        writer = csv.writer(response)
        writer.writerow([
            "Settlement ID",
            "Period Start",
            "Period End",
            "Total Amount",
            "Payout Count",
            "Status",
            "Executed At",
        ])

        for s in settlements:
            writer.writerow([
                s.id,
                s.period_start,
                s.period_end,
                str(s.vendor_total or "0.00"),
                s.payouts_count,
                s.status,
                s.executed_at,
            ])

        return response
