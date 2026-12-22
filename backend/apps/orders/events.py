from django.db import transaction
from apps.common.kafka_client import publish
from apps.notifications.utils import send_notification_event


def publish_order_created(order):
    if not order.id:
        raise ValueError("Order must be saved before publishing")

    customer_email = None
    if order.user and order.user.email:
        customer_email = order.user.email
    elif order.customer_info:
        customer_email = order.customer_info.get("email")

    payload = {
        "order_id": order.id,
        "user_id": order.user_id,
        "total_amount": float(order.total_amount),
        "order_status": order.order_status,
        "customer_email": customer_email,
        "items": [
            {
                "product_id": it.product_id,
                "sku": it.sku,
                "qty": it.qty,
                "price": float(it.price),
            }
            for it in order.items.all()
        ],
    }

    def _publish():
        publish("order.created", payload)
        send_notification_event("order.created", payload)

    transaction.on_commit(_publish)
