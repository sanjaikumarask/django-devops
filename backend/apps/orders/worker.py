from django.db import transaction
from apps.common.kafka_client import get_consumer, publish
from apps.orders.models import Order


def run_orders_worker():
    consumer = get_consumer("order.created", "orders_group")

    if consumer is None:
        print("[orders_worker] ❌ Kafka consumer not connected. Exiting.")
        return

    for msg in consumer:
        event = msg.value or {}

        order_id = event.get("order_id")
        amount = event.get("total_amount")

        if not order_id or amount is None:
            continue

        try:
            with transaction.atomic():
                order = Order.objects.select_for_update().get(id=order_id)

                # ✅ correct idempotency
                if order.order_status != Order.STATUS_DRAFT:
                    continue

                order.order_status = Order.STATUS_CREATED
                order.save(update_fields=["order_status"])

        except Order.DoesNotExist:
            continue

        publish(
            "payment.requested",
            {
                "order_id": order.id,
                "amount": float(order.total_amount),
            },
        )
