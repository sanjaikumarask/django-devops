from django.conf import settings
from django.shortcuts import get_object_or_404

import razorpay

from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status

from apps.orders.models import Order
from apps.common.kafka_client import publish


# ============================================================
# RAZORPAY CLIENT INIT
# ============================================================
RAZORPAY_KEY_ID = getattr(settings, "RAZORPAY_KEY_ID", None)
RAZORPAY_KEY_SECRET = getattr(settings, "RAZORPAY_KEY_SECRET", None)

razorpay_client = None
if RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET:
    try:
        razorpay_client = razorpay.Client(
            auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET)
        )
    except Exception:
        razorpay_client = None


# ============================================================
# CREATE RAZORPAY ORDER
# ============================================================
@api_view(["POST"])
@permission_classes([AllowAny])
def create_payment_order(request):
    key_id = getattr(settings, "RAZORPAY_KEY_ID", None)
    key_secret = getattr(settings, "RAZORPAY_KEY_SECRET", None)

    if not key_id or not key_secret:
        return Response(
            {"detail": "Razorpay not configured on server"},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    try:
        client = razorpay.Client(auth=(key_id, key_secret))
    except Exception as e:
        return Response(
            {"detail": f"Failed to initialize Razorpay: {str(e)}"},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    order_id = request.data.get("order_id")
    if not order_id:
        return Response(
            {"detail": "order_id is required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    order = get_object_or_404(Order, id=order_id)

    # Ownership check
    if order.user_id:
        if not request.user.is_authenticated or (not request.user.is_staff and order.user_id != request.user.id):
            return Response({"detail": "Not allowed"}, status=status.HTTP_403_FORBIDDEN)
    else:
        guest_id = (
            request.headers.get("X-Guest-Id")
            or request.data.get("guest_id")
            or request.query_params.get("guest_id")
        )
        if not guest_id or guest_id != order.guest_id:
            return Response({"detail": "Not allowed"}, status=status.HTTP_403_FORBIDDEN)

    if order.payment_status == Order.PAYMENT_PAID:
        return Response(
            {"detail": "Order is already paid"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if order.order_status in {Order.STATUS_CANCELLED, Order.STATUS_FAILED}:
        return Response(
            {"detail": "Order cannot be paid"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if order.total_amount <= 0:
        return Response(
            {"detail": "Invalid order amount"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        razorpay_order = client.order.create({
            "amount": int(order.total_amount * 100),
            "currency": "INR",
            "payment_capture": 1,
        })
    except Exception as e:
        # Check for authentication failed specifically
        err_msg = str(e)
        if "Authentication failed" in err_msg:
            return Response(
                {"detail": "Razorpay authentication failed. Please check server keys."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(
            {"detail": f"Razorpay error: {err_msg}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    # Update order info
    info = order.customer_info or {}
    info["razorpay_order_id"] = razorpay_order["id"]
    order.customer_info = info
    
    # Transition to CREATED
    if order.order_status == Order.STATUS_DRAFT:
        order.order_status = Order.STATUS_CREATED
    
    order.save(update_fields=["customer_info", "order_status"])

    return Response(
        {
            "razorpay_key": key_id,
            "razorpay_order_id": razorpay_order["id"],
            "amount": int(order.total_amount * 100),
            "amount_rupees": float(order.total_amount),
            "currency": "INR",
            "order_id": order.id,
        },
        status=status.HTTP_200_OK,
    )


# ============================================================
# VERIFY PAYMENT
# ============================================================
class VerifyPaymentAPI(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        order_id = request.data.get("order_id")
        payment_id = request.data.get("razorpay_payment_id")
        signature = request.data.get("razorpay_signature")

        if not all([order_id, payment_id]):
            return Response(
                {"detail": "Missing payment fields"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order = get_object_or_404(Order, id=order_id)

        # Ownership check
        if order.user_id:
            if not request.user.is_authenticated or (not request.user.is_staff and order.user_id != request.user.id):
                return Response({"detail": "Not allowed"}, status=status.HTTP_403_FORBIDDEN)
        else:
            guest_id = (
                request.headers.get("X-Guest-Id")
                or request.data.get("guest_id")
                or request.query_params.get("guest_id")
            )
            if not guest_id or guest_id != order.guest_id:
                return Response({"detail": "Not allowed"}, status=status.HTTP_403_FORBIDDEN)

        # Already paid → idempotent success
        if order.payment_status == Order.PAYMENT_PAID:
            return Response(
                {"status": "payment_success", "order_id": order.id},
                status=status.HTTP_200_OK,
            )

        # =====================================================
        # 🧪 DEBUG / TEST MODE (ONLY when explicitly no Razorpay secret configured)
        # =====================================================
        if settings.DEBUG and not getattr(settings, "RAZORPAY_KEY_SECRET", ""):
            order.payment_id = payment_id
            order.payment_status = Order.PAYMENT_PAID
            order.order_status = Order.STATUS_CONFIRMED

            info = order.customer_info or {}
            info["payment_id"] = payment_id
            info["payment_mode"] = "TEST"
            order.customer_info = info

            order.save(update_fields=[
                "payment_id",
                "payment_status",
                "order_status",
                "customer_info",
            ])

            from apps.notifications.utils import send_notification_event
            send_notification_event("payment.success", {
                "order_id": order.id,
                "payment_id": order.payment_id,
                "total_amount": float(order.total_amount),
                "user_id": order.user_id,
            })

            return Response(
                {"status": "payment_success", "mode": "test"},
                status=status.HTTP_200_OK,
            )

        # =====================================================
        # 🔐 PRODUCTION VERIFICATION
        # =====================================================
        if not razorpay_client:
            return Response(
                {"detail": "Razorpay not configured"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        if not signature:
            return Response(
                {"detail": "razorpay_signature missing"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        rp_order_id = (order.customer_info or {}).get("razorpay_order_id")
        if not rp_order_id:
            return Response(
                {"detail": "razorpay_order_id missing"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            razorpay_client.utility.verify_payment_signature({
                "razorpay_order_id": rp_order_id,
                "razorpay_payment_id": payment_id,
                "razorpay_signature": signature,
            })
        except Exception:
            return Response(
                {"detail": "Invalid payment signature"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order.payment_id = payment_id
        order.payment_status = Order.PAYMENT_PAID
        order.order_status = Order.STATUS_CONFIRMED

        info = order.customer_info or {}
        info["payment_id"] = payment_id
        order.customer_info = info

        order.save(update_fields=[
            "payment_id",
            "payment_status",
            "order_status",
            "customer_info",
        ])

        from apps.notifications.utils import send_notification_event
        send_notification_event("payment.success", {
            "order_id": order.id,
            "payment_id": payment_id,
            "total_amount": float(order.total_amount),
            "user_id": order.user_id,
        })

        return Response(
            {"status": "payment_success", "order_id": order.id},
            status=status.HTTP_200_OK,
        )
