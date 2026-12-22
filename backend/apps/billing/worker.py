import os
from django.conf import settings
from django.db import transaction
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

from apps.common.kafka_client import get_consumer, publish
from apps.common.realtime import push_order_update
from apps.orders.models import Order
from apps.billing.models import Invoice


def _get_order_total(order):
    total = getattr(order, "total", None)
    if total is None:
        total = getattr(order, "total_amount", None)
    return total


def generate_invoice_pdf(order, invoice_id: str) -> str:
    invoices_dir = os.path.join(settings.MEDIA_ROOT, "invoices")
    os.makedirs(invoices_dir, exist_ok=True)

    file_path = os.path.join(invoices_dir, f"{invoice_id}.pdf")

    c = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4
    y = height - 50

    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, y, "INVOICE")
    y -= 40

    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Invoice ID: {invoice_id}")
    y -= 15
    c.drawString(50, y, f"Order ID: {order.id}")
    y -= 15
    c.drawString(50, y, f"Date: {order.created_at:%Y-%m-%d %H:%M}")
    y -= 25

    customer_info = order.customer_info or {}
    name = (
        f"{customer_info.get('first_name', '')} "
        f"{customer_info.get('last_name', '')}"
    ).strip() or "Customer"

    email = customer_info.get("email", "")

    c.drawString(50, y, f"Customer: {name}")
    y -= 15
    c.drawString(50, y, f"Email: {email}")
    y -= 25

    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Items")
    y -= 20
    c.setFont("Helvetica", 10)

    for item in order.items.all():
        c.drawString(
            50,
            y,
            f"{item.name} x {item.qty} — ₹{item.price}",
        )
        y -= 15
        if y < 100:
            c.showPage()
            y = height - 50
            c.setFont("Helvetica", 10)

    total = _get_order_total(order) or 0
    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, f"Total: ₹{total}")

    c.showPage()
    c.save()
    return file_path


def update_order_invoice(order, invoice_obj):
    """
    🔥 Domain-safe, idempotent update
    """
    with transaction.atomic():
        # ✅ Correct way to check one-to-one
        try:
            if hasattr(order, "invoice"):
                return
        except Exception:
            pass

        # ✅ Enforce valid state (transition to confirmed if paid)
        if order.order_status in (Order.STATUS_DRAFT, Order.STATUS_CREATED):
             order.order_status = Order.STATUS_CONFIRMED
        
        # Payment is paid if we are generating invoice
        order.payment_status = Order.PAYMENT_PAID
        
        order.save(
            update_fields=[
                "order_status",
                "payment_status",
            ]
        )

        print(f"[billing_worker] ✅ Order {order.id} CONFIRMED & INVOICED")



def run_billing_worker():
    consumer = get_consumer("payment.success", "billing_group")
    print("[billing_worker] 🚀 Started. Listening on payment.success")

    for msg in consumer:
        data = msg.value
        print("[billing_worker] 📥 Received:", data)

        order_id = data.get("order_id")
        if not order_id:
            continue

        try:
            order = (
                Order.objects
                .select_related("user")
                .prefetch_related("items")
                .get(id=order_id)
            )
        except Order.DoesNotExist:
            continue

        total = _get_order_total(order)
        if total is None:
            continue

        invoice_id = f"INV-{order.id}"
        invoice_obj, _ = Invoice.objects.get_or_create(
            order=order,
            defaults={
                "invoice_id": invoice_id,
                "amount": total,
            },
        )

        try:
            pdf_path = generate_invoice_pdf(order, invoice_id)
            from django.core.files import File
            with open(pdf_path, "rb") as f:
                invoice_obj.pdf_file.save(f"{invoice_id}.pdf", File(f), save=True)
            # Cleanup local temp file
            if os.path.exists(pdf_path):
                os.remove(pdf_path)
        except Exception as e:
            print("[billing_worker] ❌ PDF error:", e)
            continue

        update_order_invoice(order, invoice_obj)

        try:
            push_order_update(order_id, {
                "event": "billing.invoice_generated",
                "order_id": order_id,
                "invoice_id": invoice_id,
            })
        except Exception:
            pass

        customer_info = order.customer_info or {}
        email = (
            customer_info.get("email")
            or (order.user.email if order.user else None)
        )

        if email:
            publish("notification.send", {
                "order_id": order_id,
                "invoice_id": invoice_id,
                "email": email,
                "name": customer_info.get("first_name", "Customer"),
                "total": float(total),
            })

        publish("shipping.create", {"order_id": order_id})
