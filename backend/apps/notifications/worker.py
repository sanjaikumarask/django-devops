from django.db import transaction
from django.core.mail import EmailMultiAlternatives
from django.core.files.storage import default_storage

from apps.common.kafka_client import get_consumer, publish
from apps.common.realtime import push_order_update
from apps.orders.models import Order, OrderItem
from apps.billing.models import Invoice


def run_notification_worker():
    consumer = get_consumer("notification.send", "notifications_group")
    print("[notification_worker] 🚀 Started. Listening on notification.send")

    for kafka_msg in consumer:
        data = kafka_msg.value
        print("[notification_worker] 📥 Received:", data)

        email = data.get("email")
        order_id = data.get("order_id")
        invoice_id = data.get("invoice_id")
        name = data.get("name", "Customer")
        total = data.get("total")

        if not email or not order_id or not invoice_id:
            print("[notification_worker] ❌ Invalid payload:", data)
            continue

        # --------------------------------------------------
        # 🔒 Lock order row + idempotency
        # --------------------------------------------------
        with transaction.atomic():
            try:
                order = Order.objects.select_for_update().get(id=order_id)
            except Order.DoesNotExist:
                print(f"[notification_worker] ❌ Order {order_id} not found")
                continue

            if order.notification_sent:
                print(f"[notification_worker] ⚠️ Already sent for order {order_id}, skipping")
                continue

            items = list(OrderItem.objects.filter(order=order))

        # --------------------------------------------------
        # 🧾 Build email items
        # --------------------------------------------------
        items_html = ""
        items_text = ""
        for item in items:
            line = f"{item.name} × {item.qty} — ₹{item.price}"
            items_html += f"<li>{line}</li>"
            items_text += f"- {line}\n"

        # --------------------------------------------------
        # 📄 Load invoice PDF
        # --------------------------------------------------
        pdf_bytes = None
        try:
            invoice = Invoice.objects.get(invoice_id=invoice_id)
            if invoice.pdf_file:
                with default_storage.open(invoice.pdf_file.name, "rb") as f:
                    pdf_bytes = f.read()
        except Exception as e:
            print("[notification_worker] ⚠️ Invoice load failed:", e)

        subject = f"Your Invoice for Order #{order_id}"

        text_body = f"""
Hi {name},

Your payment for Order #{order_id} was successful.

Items:
{items_text}

Total: ₹{total}
Invoice ID: {invoice_id}

– MyStore
""".strip()

        html_body = f"""
<h2>Hi {name},</h2>
<p>Payment successful for <strong>Order #{order_id}</strong>.</p>
<ul>{items_html}</ul>
<p><strong>Total:</strong> ₹{total}</p>
<p>Invoice ID: {invoice_id}</p>
"""

        # --------------------------------------------------
        # 📧 Send email
        # --------------------------------------------------
        try:
            email_msg = EmailMultiAlternatives(subject, text_body, None, [email])
            email_msg.attach_alternative(html_body, "text/html")

            if pdf_bytes:
                email_msg.attach(f"{invoice_id}.pdf", pdf_bytes, "application/pdf")

            email_msg.send()
            print(f"[notification_worker] ✔ Email sent to {email}")

        except Exception as e:
            print("[notification_worker] ❌ Email failed:", e)
            continue

        # --------------------------------------------------
        # ✅ Finalize order (THIS WAS MISSING)
        # --------------------------------------------------
        with transaction.atomic():
            Order.objects.filter(
                id=order_id,
                notification_sent=False,
            ).update(
                notification_sent=True,
                order_status="COMPLETED",
            )

        print(f"[notification_worker] 📩 Marked sent & completed for order {order_id}")

        # --------------------------------------------------
        # 🔔 WebSocket push
        # --------------------------------------------------
        try:
            push_order_update(order_id, {
                "event": "notification.sent",
                "order_id": order_id,
            })
        except Exception:
            pass

        # --------------------------------------------------
        # 📤 Kafka event
        # --------------------------------------------------
        publish("notification.sent", {
            "order_id": order_id,
            "invoice_id": invoice_id,
            "email": email,
        })
