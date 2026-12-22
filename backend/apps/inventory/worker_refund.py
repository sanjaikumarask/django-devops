# apps/inventory/worker_refund.py

from apps.common.kafka_client import get_consumer
from apps.inventory.services.refund import refund_order
from apps.orders.models import Order


def run_inventory_refund_worker():
    print("[inventory_refund_worker] Listening on: payment.refund")

    consumer = get_consumer("payment.refund", group_id="inventory_refund")

    for message in consumer:
        payload = message.value
        order_id = payload.get("order_id")

        if not order_id:
            print("[inventory_refund_worker] ❌ Missing order_id:", payload)
            continue

        try:
            order = Order.objects.get(id=order_id)
            refund_order(order=order)
            print(f"[inventory_refund_worker] ✅ Inventory refunded for order {order_id}")

        except Exception as e:
            # IMPORTANT: never crash consumer
            print(
                f"[inventory_refund_worker] ❌ Refund failed for order {order_id}: {e}"
            )
