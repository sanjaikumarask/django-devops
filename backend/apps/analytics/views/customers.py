from django.utils.timezone import now, timedelta
from django.db.models import Count, Q
from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from django.contrib.auth import get_user_model

User = get_user_model()


class CustomerSegmentsAPI(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        today = now()
        thirty_days_ago = today - timedelta(days=30)

        users = User.objects.filter(is_staff=False)

        # New users (joined in last 30 days)
        new_users = users.filter(
            date_joined__gte=thirty_days_ago
        ).count()

        # Repeat customers (>= 2 PAID orders)
        repeat_customers = (
            users
            .filter(orders__payment_status="PAID")
            .annotate(
                paid_orders=Count(
                    "orders",
                    filter=Q(orders__payment_status="PAID")
                )
            )
            .filter(paid_orders__gte=2)
            .distinct()
            .count()
        )

        # Churned customers (joined >30 days ago, NO paid orders)
        churned_customers = (
            users
            .filter(date_joined__lt=thirty_days_ago)
            .exclude(orders__payment_status="PAID")
            .count()
        )

        return Response({
            "new_users": new_users,
            "repeat_customers": repeat_customers,
            "churned_customers": churned_customers,
        })
