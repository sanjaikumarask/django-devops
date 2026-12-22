from decimal import Decimal
from datetime import timedelta

from django.db.models import Sum
from django.utils.timezone import now

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.vendor_panel.permissions import IsVendorUser
from apps.payments.models import VendorPayout


class VendorPayoutSummaryAPI(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]

    def get(self, request):
        vendor = request.user.vendor

        # =============================
        # PENDING PAYOUT (THIS VENDOR)
        # =============================
        pending_amount = (
            VendorPayout.objects
            .filter(
                vendor=vendor,
                status=VendorPayout.STATUS_PENDING,
            )
            .aggregate(total=Sum("net_amount"))["total"]
            or Decimal("0.00")
        )

        # =============================
        # LAST PAID PAYOUT
        # =============================
        last_paid = (
            VendorPayout.objects
            .filter(
                vendor=vendor,
                status=VendorPayout.STATUS_PAID,
                settlement_batch__isnull=False,
            )
            .select_related("settlement_batch")
            .order_by("-settlement_batch__executed_at")
            .first()
        )

        last_paid_amount = (
            last_paid.net_amount if last_paid else Decimal("0.00")
        )

        last_paid_date = (
            last_paid.settlement_batch.executed_at
            if last_paid else None
        )

        # =============================
        # NEXT PAYOUT ETA (STATIC)
        # =============================
        next_payout_eta = None
        if pending_amount > 0:
            next_payout_eta = (now() + timedelta(days=7)).date()

        # =============================
        # 🔴 IMPORTANT PART 🔴
        # FORCE STRING FORMATTING
        # =============================
        return Response({
            "pending_amount": f"{pending_amount:.2f}",
            "last_paid_amount": f"{last_paid_amount:.2f}",
            "last_paid_date": last_paid_date,
            "next_payout_eta": next_payout_eta,
        })
