from apps.common.kafka_client import get_producer

def notify(topic, message):
    try:
        producer = get_producer()
        producer.send(topic, message)
        producer.flush()
    except Exception as e:
        print(f"[notify] Kafka failed: {e}")

def send_notification_event(event, data):
    """
    1) Persist to DB for App UI
    2) Push to Kafka for worker (email/etc)
    """
    from .models import Notification
    
    user_id = data.get("user_id")
    if user_id:
        title, message, n_type = generate_notification_data(event, data)
        if title:
            Notification.objects.create(
                user_id=user_id,
                title=title,
                message=message,
                notification_type=n_type
            )

    notify(event, data)

def generate_notification_data(event, data):
    """
    Maps events to human-readable text
    """
    if event == "order.created":
        return (
            "Order Placed!",
            f"Your order #{data.get('order_id')} has been placed successfully.",
            "ORDER"
        )
    elif event == "order.status_update":
        return (
            "Order Status Update",
            f"Order #{data.get('order_id')} status is now: {data.get('status')}.",
            "ORDER"
        )
    elif event == "payment.success":
        return (
            "Payment Successful",
            f"Payment for Order #{data.get('order_id')} was successful.",
            "SYSTEM"
        )
    elif event == "profile.updated":
        return (
            "Profile Updated",
            "Your profile information has been updated successfully.",
            "SYSTEM"
        )
    
    return None, None, None
