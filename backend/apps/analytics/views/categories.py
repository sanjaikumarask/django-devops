from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from django.db.models import Sum, Count, F

from apps.orders.models import OrderItem
from apps.products.models import Category

class CategorySalesAPI(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        stats = (
            OrderItem.objects.filter(order__payment_status="PAID")
            .values("product__category__name")
            .annotate(
                total_revenue=Sum(F("price") * F("qty")),
                total_qty=Sum("qty")
            )
            .order_by("-total_revenue")
        )
        return Response(list(stats))

class CategoryDistributionAPI(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        dist = (
            Category.objects.annotate(product_count=Count("products"))
            .values("name", "product_count")
            .order_by("-product_count")
        )
        return Response(list(dist))
