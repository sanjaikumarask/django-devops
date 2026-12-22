from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from django.db.models import Sum

from apps.orders.models import OrderItem

class TopProductsAPI(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        top = (
            OrderItem.objects.filter(order__payment_status="PAID")
            .values(
                "product__id",
                "product__sku",
                "product__name",
            )
            .annotate(total_sold=Sum("qty"))
            .order_by("-total_sold")
        )
        return Response(list(top))
