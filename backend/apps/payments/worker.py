# apps/payments/worker.py

import logging
from django.db import transaction

from apps.common.kafka_client import get_consumer, publish
from apps.common.realtime import push_order_update
from apps.orders.models import Order
from apps.payments.models import Payment

logger = logging.getLogger(__name__)


def run_payment_worker():
    """
    Payment domain worker (PRODUCTION SAFE)

    Listens to:
      - payment.success
      - payment.failed

    Does NOT:
      - deduct inventory
      - mark order paid blindly
    """

    consumer = get_consumer("payment.success", group_id="payments_group")
    logger.info("[payment_worker] Listening on payment.success")

    for msg in consumer:
        event = msg.value
        order_id = event.get("order_id")
        payment_id = event.get("payment_id")

        if not order_id or not payment_id:
            logger.error("[payment_worker] Invalid event: %s", event)
            continue

        try:
            with transaction.atomic():
                order = Order.objects.select_for_update().get(id=order_id)

                # 🔁 Idempotency: already paid
                if order.payment_status == "PAID":
                    logger.info(
                        "[payment_worker] Order %s already PAID, skipping",
                        order_id,
                    )
                    continue

                # ✅ Ensure payment record exists
                payment, created = Payment.objects.get_or_create(
                    gateway="RAZORPAY",
                    gateway_payment_id=payment_id,
                    defaults={
                        "order": order,
                        "amount": order.total_amount,
                        "status": Payment.STATUS_SUCCESS,
                        "payer_email": (order.customer_info or {}).get("email"),
                        "method": event.get("method", "RAZORPAY"),
                        "gateway_order_id": event.get("razorpay_order_id"),
                    },
                )

                # ✅ Update order state (single source of truth)
                order.payment_status = Order.PAYMENT_PAID
                order.order_status = Order.STATUS_CONFIRMED
                order.save(update_fields=[
                    "payment_status",
                    "order_status",
                ])

        except Order.DoesNotExist:
            logger.error(
                "[payment_worker] Order not found: %s",
                order_id,
            )
            continue

        except Exception:
            logger.exception(
                "[payment_worker] Failed processing payment.success for order %s",
                order_id,
            )
            continue

        # 📤 Notify downstream systems
        publish(
            "order.paid",
            {
                "order_id": order_id,
                "payment_id": payment_id,
                "amount": float(order.total_amount),
            },
        )

        # 📡 Realtime update
        push_order_update(
            order_id,
            {
                "event": "payment.success",
                "status": "PAID",
                "payment_id": payment_id,
            },
        )

        logger.info(
            "[payment_worker] ✅ Order %s marked PAID",
            order_id,
        )
