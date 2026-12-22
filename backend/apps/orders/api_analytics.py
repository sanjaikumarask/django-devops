# apps/orders/api_analytics.py

from datetime import timedelta
from django.utils.timezone import now
from django.db.models import Sum, Count
from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .models import Order
from django.contrib.auth import get_user_model

User = get_user_model()


class AdminMetricsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        today = now().date()
        last_30 = today - timedelta(days=30)

        # Revenue from PAID orders only
        total_revenue = (
            Order.objects.filter(payment_status="PAID")
            .aggregate(sum=Sum("total_amount"))
            .get("sum") or 0
        )

        # Order count in last 30 days
        orders_last_30 = Order.objects.filter(
            created_at__date__gte=last_30
        ).count()

        # New users in last 30 days
        new_users_last_30 = User.objects.filter(
            date_joined__date__gte=last_30
        ).count()

        # Daily revenue + order counts
        daily = (
            Order.objects.filter(created_at__date__gte=last_30)
            .values("created_at__date")
            .annotate(
                revenue=Sum("total_amount"),
                orders=Count("id"),
            )
            .order_by("created_at__date")
        )

        return Response(
            {
                "total_revenue": float(total_revenue),
                "orders_last_30": orders_last_30,
                "new_users_last_30": new_users_last_30,
                "daily": list(daily),
            }
        )