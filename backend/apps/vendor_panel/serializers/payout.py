from decimal import Decimal, ROUND_HALF_UP

from django.db.models import Sum, Count
from rest_framework import serializers

from apps.payments.models import VendorPayout, SettlementBatch


def money(value):
    if value is None:
        value = Decimal("0.00")
    return str(
        Decimal(value).quantize(
            Decimal("0.00"),
            rounding=ROUND_HALF_UP,
        )
    )


class VendorPayoutSummarySerializer(serializers.Serializer):
    pending_amount = serializers.CharField()
    last_paid_amount = serializers.CharField()
    last_paid_date = serializers.DateTimeField(allow_null=True)
    next_payout_eta = serializers.DateField(allow_null=True)

    def __init__(self, *, vendor, **kwargs):
        super().__init__(**kwargs)
        self.vendor = vendor

    @property
    def data(self):
        vendor = self.vendor

        pending = (
            VendorPayout.objects.filter(
                vendor=vendor,
                status=VendorPayout.STATUS_PENDING,
            )
            .aggregate(total=Sum("net_amount"))["total"]
            or Decimal("0.00")
        )

        last_paid = (
            VendorPayout.objects.filter(
                vendor=vendor,
                status=VendorPayout.STATUS_PAID,
                settlement_batch__isnull=False,
            )
            .select_related("settlement_batch")
            .order_by("-settlement_batch__executed_at")
            .first()
        )

        return {
            "pending_amount": money(pending),
            "last_paid_amount": money(
                last_paid.net_amount if last_paid else Decimal("0.00")
            ),
            "last_paid_date": (
                last_paid.settlement_batch.executed_at
                if last_paid
                else None
            ),
            "next_payout_eta": None,  # keep logic out of serializer
        }



class VendorPayoutHistorySerializer(serializers.Serializer):
    settlement_id = serializers.IntegerField()
    period = serializers.DictField()
    total_amount = serializers.CharField()
    status = serializers.CharField()
    executed_at = serializers.DateTimeField(allow_null=True)
    payouts_count = serializers.IntegerField()

    def __init__(self, settlement: SettlementBatch, **kwargs):
        super().__init__(**kwargs)
        self.settlement = settlement

    @property
    def data(self):
        s = self.settlement

        agg = VendorPayout.objects.filter(
            settlement_batch=s
        ).aggregate(
            total=Sum("net_amount"),
            count=Count("id"),
        )

        return {
            "settlement_id": s.id,
            "period": {
                "start": s.period_start,
                "end": s.period_end,
            },
            "total_amount": money(agg["total"]),
            "status": s.status,
            "executed_at": s.executed_at,
            "payouts_count": agg["count"],
        }
