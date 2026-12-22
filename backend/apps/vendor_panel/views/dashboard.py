from decimal import Decimal
from datetime import timedelta

from django.db.models import (
    Sum,
    F,
    ExpressionWrapper,
    DecimalField,
    IntegerField,
)
from django.db.models.functions import TruncDate
from django.utils.timezone import now

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.vendor_panel.permissions import IsVendorUser
from apps.orders.models import VendorOrder, OrderItem
from apps.products.models import Product
from apps.inventory.models import Inventory
from apps.payments.models import VendorPayout


LOW_STOCK_THRESHOLD = 5
ORDER_DISPATCH_SLA_HOURS = 24

class VendorDashboardAPI(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]

    def get_date_range(self, request):
        range_param = request.query_params.get("range", "7d")
        end = now()

        if range_param == "today":
            start = end.replace(hour=0, minute=0, second=0, microsecond=0)
        elif range_param == "30d":
            start = end - timedelta(days=30)
        else:
            start = end - timedelta(days=7)

        return start, end, range_param

    def get(self, request):
        vendor = request.user.vendor
        start, end, range_param = self.get_date_range(request)
        now_ts = now()

        vendor_orders = VendorOrder.objects.filter(
            vendor=vendor,
            created_at__range=(start, end),
        )

        # =============================
        # KPI COUNTS (FIXED)
        # =============================
        total_orders = vendor_orders.count()

        seller_action_pending = vendor_orders.filter(
            status__in=[
                VendorOrder.STATUS_PLACED,
                VendorOrder.STATUS_ACCEPTED,
            ]
        ).count()

        ready_to_ship = vendor_orders.filter(
            status=VendorOrder.STATUS_PACKED,
            shipment__status="REQUESTED",
        ).count()

        in_transit_orders = vendor_orders.filter(
            shipment__status="SHIPPED"
        ).count()

        delivered_orders = vendor_orders.filter(
            status=VendorOrder.STATUS_DELIVERED
        ).count()

        # =============================
        # REVENUE (DELIVERED ONLY)
        # =============================
        revenue_expr = ExpressionWrapper(
            F("price") * F("qty"),
            output_field=DecimalField(max_digits=12, decimal_places=2),
        )

        revenue = (
            OrderItem.objects.filter(
                vendor_order__vendor=vendor,
                vendor_order__status=VendorOrder.STATUS_DELIVERED,
                created_at__range=(start, end),
            )
            .aggregate(total=Sum(revenue_expr))["total"]
            or Decimal("0.00")
        )

        total_products = Product.objects.filter(vendor=vendor).count()

        # =============================
        # LOW STOCK (CORRECT)
        # =============================
        available_stock_expr = ExpressionWrapper(
            F("total_stock") - F("reserved_stock") - F("sold_stock"),
            output_field=IntegerField(),
        )

        low_stock_products = (
            Inventory.objects
            .filter(vendor=vendor)
            .annotate(available_stock=available_stock_expr)
            .filter(available_stock__lte=LOW_STOCK_THRESHOLD)
            .count()
        )

        # =============================
        # PAYOUTS
        # =============================
        pending_settlement = (
            VendorPayout.objects.filter(
                vendor=vendor,
                status=VendorPayout.STATUS_PENDING,
            )
            .aggregate(total=Sum("net_amount"))["total"]
            or Decimal("0.00")
        )

        next_payout = (
            VendorPayout.objects
            .filter(
                vendor=vendor,
                status=VendorPayout.STATUS_PENDING,
            )
            .order_by("created_at")
            .first()
        )

        # =============================
        # ALERT ENGINE (FIXED SLA)
        # =============================
        alerts = []

        sla_breached_count = VendorOrder.objects.filter(
            vendor=vendor,
            status__in=[
                VendorOrder.STATUS_PLACED,
                VendorOrder.STATUS_ACCEPTED,
            ],
            created_at__lte=now_ts - timedelta(hours=ORDER_DISPATCH_SLA_HOURS),
        ).count()

        if sla_breached_count:
            alerts.append({
                "type": "danger",
                "message": f"{sla_breached_count} orders breaching SLA",
            })

        if seller_action_pending:
            alerts.append({
                "type": "warning",
                "message": f"{seller_action_pending} orders awaiting your action",
            })

        if low_stock_products:
            alerts.append({
                "type": "warning",
                "message": f"{low_stock_products} products low on stock",
            })

        if pending_settlement:
            alerts.append({
                "type": "info",
                "message": f"₹{pending_settlement} pending settlement",
            })

        # =============================
        # SALES TREND
        # =============================
        sales_qs = (
            OrderItem.objects.filter(
                vendor_order__vendor=vendor,
                vendor_order__status=VendorOrder.STATUS_DELIVERED,
                created_at__range=(start, end),
            )
            .annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(total=Sum(revenue_expr))
            .order_by("day")
        )

        sales_map = {row["day"]: row["total"] for row in sales_qs}

        sales_chart = []
        current_day = start.date()
        last_day = end.date()

        while current_day <= last_day:
            sales_chart.append({
                "day": current_day.strftime("%a"),
                "value": sales_map.get(current_day, Decimal("0.00")),
            })
            current_day += timedelta(days=1)

        # =============================
        # FINAL RESPONSE
        # =============================
        return Response({
            "range": range_param,
            "kpis": {
                "total_orders": total_orders,
                "seller_action_pending": seller_action_pending,
                "ready_to_ship": ready_to_ship,
                "in_transit_orders": in_transit_orders,
                "delivered_orders": delivered_orders,
                "revenue": revenue,
                "total_products": total_products,
                "low_stock_products": low_stock_products,
                "pending_settlement": pending_settlement,
                "next_payout_date": next_payout.created_at if next_payout else None,
            },
            "alerts": alerts,
            "charts": {
                "sales": sales_chart,
            },
        })
