from django.utils.timezone import now, timedelta
from django.db.models import Sum
from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from apps.orders.models import Order


class SalesSummaryAPI(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        now_dt = now()

        start_of_day = now_dt.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)

        seven_days = now_dt - timedelta(days=7)
        thirty_days = now_dt - timedelta(days=30)

        today_revenue = (
            Order.objects.filter(
                payment_status="PAID",
                created_at__gte=start_of_day,
                created_at__lt=end_of_day,
            ).aggregate(total=Sum("total_amount"))["total"] or 0
        )

        last_7_days_revenue = (
            Order.objects.filter(
                payment_status="PAID",
                created_at__gte=seven_days,
            ).aggregate(total=Sum("total_amount"))["total"] or 0
        )

        monthly_revenue = (
            Order.objects.filter(
                payment_status="PAID",
                created_at__gte=thirty_days,
            ).aggregate(total=Sum("total_amount"))["total"] or 0
        )

        return Response({
            "today_revenue": float(today_revenue),
            "last_7_days_revenue": float(last_7_days_revenue),
            "monthly_revenue": float(monthly_revenue),
        })
