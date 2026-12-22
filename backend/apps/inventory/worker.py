from django.db import transaction

from apps.inventory.kafka import get_consumer
from apps.inventory.services.deduction import confirm_sale


def run_inventory_worker():
    """
    Inventory worker listening to payment.success events.
    """

    print("[inventory_worker] Listening on: payment.success")

    consumer = get_consumer("payment.success")

    for message in consumer:
        payload = message.value or {}
        order_id = payload.get("order_id")

        if not order_id:
            print("[inventory_worker] ❌ Missing order_id:", payload)
            continue

        print(f"[inventory_worker] Received: {payload}")

        try:
            with transaction.atomic():
                confirm_sale(order_id=order_id)  # ✅ pass raw

            print(f"[inventory_worker] ✅ Inventory confirmed for order {order_id}")

        except Exception as e:
            print(f"[inventory_worker] ❌ Worker error for order {order_id}: {e}")
