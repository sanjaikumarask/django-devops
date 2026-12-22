from datetime import timedelta
from django.db.models import Sum, Count
from django.utils import timezone
from django.db.models.functions import TruncDate

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from apps.orders.models import Order, OrderItem


# ==============================
# ADMIN DASHBOARD SUMMARY (READ-ONLY)
# ==============================
@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_dashboard_summary(request):
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    qs = Order.objects.all()

    total_orders = qs.count()
    total_revenue = qs.aggregate(
        total=Sum("total_amount")
    )["total"] or 0

    today_orders = qs.filter(
        created_at__gte=today_start
    ).count()

    today_revenue = qs.filter(
        created_at__gte=today_start
    ).aggregate(
        total=Sum("total_amount")
    )["total"] or 0

    # Order lifecycle (VALID STATES ONLY)
    created = qs.filter(order_status=Order.STATUS_CREATED).count()
    confirmed = qs.filter(order_status=Order.STATUS_CONFIRMED).count()
    completed = qs.filter(order_status=Order.STATUS_COMPLETED).count()
    failed = qs.filter(order_status=Order.STATUS_FAILED).count()

    # Payment states
    paid = qs.filter(payment_status=Order.PAYMENT_PAID).count()
    pending_payment = qs.filter(payment_status=Order.PAYMENT_PENDING).count()

    # Revenue last 7 days (SAFE)
    last_7 = now - timedelta(days=7)
    daily = (
        qs.filter(created_at__gte=last_7)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(
            orders=Count("id"),
            revenue=Sum("total_amount"),
        )
        .order_by("day")
    )

    return Response({
        "total_orders": total_orders,
        "total_revenue": float(total_revenue),
        "today_orders": today_orders,
        "today_revenue": float(today_revenue),

        "order_status": {
            "created": created,
            "confirmed": confirmed,
            "completed": completed,
            "failed": failed,
        },

        "payment_status": {
            "paid": paid,
            "pending": pending_payment,
        },

        "revenue_by_day": [
            {
                "date": row["day"],
                "orders": row["orders"],
                "revenue": float(row["revenue"] or 0),
            }
            for row in daily
        ],
    })


# ==============================
# ADMIN ORDER LIST (READ-ONLY)
# ==============================
@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_orders_list(request):
    status = request.GET.get("status")

    qs = Order.objects.all().order_by("-created_at")
    if status:
        qs = qs.filter(order_status=status)

    return Response([
        {
            "id": o.id,
            "order_status": o.order_status,
            "payment_status": o.payment_status,
            "total_amount": float(o.total_amount),
            "created_at": o.created_at.isoformat(),
            "customer_name": (
                (o.customer_info or {}).get("name")
                or (o.user.get_full_name() if o.user else "Guest")
            ),
            "email": (
                (o.customer_info or {}).get("email")
                or (o.user.email if o.user else None)
            ),
        }
        for o in qs[:200]
    ])


# ==============================
# ADMIN ORDER DETAIL (READ-ONLY)
# ==============================
@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_order_detail(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return Response({"detail": "Order not found"}, status=404)

    items = OrderItem.objects.filter(order=order)

    customer = order.customer_info or {}
    if order.user and not customer.get("email"):
        customer["email"] = order.user.email

    return Response({
        "id": order.id,
        "order_status": order.order_status,
        "payment_status": order.payment_status,
        "total_amount": float(order.total_amount),
        "payment_id": order.payment_id,
        "notification_sent": order.notification_sent,
        "created_at": order.created_at.isoformat(),
        "updated_at": order.updated_at.isoformat(),
        "customer": customer,
        "items": [
            {
                "id": it.id,
                "name": it.name,
                "sku": it.sku,
                "qty": it.qty,
                "price": float(it.price),
                "total": float(it.price * it.qty),
            }
            for it in items
        ],
    })
