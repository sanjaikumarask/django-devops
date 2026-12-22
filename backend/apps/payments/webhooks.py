import json
from decimal import Decimal
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

from apps.orders.models import Order
from apps.payments.services import mark_payment_success
from razorpay import Client


@csrf_exempt
def razorpay_webhook(request):
    if request.method != "POST":
        return HttpResponse(status=405)

    secret = getattr(settings, "RAZORPAY_WEBHOOK_SECRET", "")
    if not secret:
        return HttpResponse(status=200)

    payload_bytes = request.body
    payload_str = payload_bytes.decode("utf-8", errors="replace")
    signature = request.headers.get("X-Razorpay-Signature", "")

    client = Client(auth=None)

    # Signature verification
    try:
        client.utility.verify_webhook_signature(
            payload=payload_str,
            signature=signature,
            secret=secret,
        )
    except Exception:
        # ACK even on invalid signature to avoid retry storms
        return HttpResponse(status=200)

    try:
        data = json.loads(payload_str)
    except ValueError:
        return HttpResponse(status=400)

    if data.get("event") != "payment.captured":
        return HttpResponse(status=200)

    entity = data["payload"]["payment"]["entity"]

    razorpay_order_id = entity["order_id"]
    payment_id = entity["id"]
    amount = Decimal(entity["amount"]) / 100
    method = entity.get("method")
    payer_email = entity.get("email")

    # Resolve order
    order = Order.objects.filter(customer_info__razorpay_order_id=razorpay_order_id).first()
    if not order:
        return HttpResponse(status=200)

    mark_payment_success(
        order_id=order.id,
        gateway="razorpay",
        gateway_order_id=razorpay_order_id,
        gateway_payment_id=payment_id,
        method=method,
        payer_email=payer_email,
        amount=amount,
        raw_payload=data,
    )

    return HttpResponse(status=200)
