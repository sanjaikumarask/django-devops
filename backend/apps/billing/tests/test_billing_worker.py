import os
import pytest

from django.conf import settings

from apps.billing.worker import (
    generate_invoice_pdf,
    update_order_invoice,
    run_billing_worker,
)
from apps.billing.models import Invoice
from apps.orders.models import Order


@pytest.mark.django_db
def test_update_order_invoice():
    """
    Billing should:
    - attach invoice
    - NOT control payment state
    """
    order = Order.objects.create(
        total_amount=500,
        customer_info={"first_name": "A"},
    )

    invoice = Invoice.objects.create(
        order=order,
        invoice_id="INV-1",
        amount=500,
        pdf_file="dummy.pdf",
    )

    update_order_invoice(order, invoice)
    order.refresh_from_db()

    assert order.invoice == invoice
    # ❗ payment is NOT billing responsibility
    assert order.is_paid is False


@pytest.mark.django_db
def test_update_order_invoice_idempotent():
    """
    Running billing twice must not break state.
    """
    order = Order.objects.create(
        total_amount=500,
        customer_info={"first_name": "A"},
    )

    invoice = Invoice.objects.create(
        order=order,
        invoice_id="INV-1",
        amount=500,
        pdf_file="dummy.pdf",
    )

    update_order_invoice(order, invoice)
    update_order_invoice(order, invoice)

    order.refresh_from_db()

    assert order.invoice == invoice
    assert order.is_paid is False


@pytest.mark.django_db
def test_generate_invoice_pdf(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path

    order = Order.objects.create(
        total_amount=100,
        customer_info={
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
        },
    )

    invoice_id = "INV-TEST"
    pdf_path = generate_invoice_pdf(order, invoice_id)

    assert os.path.exists(pdf_path)
    assert pdf_path.endswith(f"{invoice_id}.pdf")


@pytest.mark.django_db
def test_run_billing_worker_full_flow(mocker):
    """
    payment.success →
    invoice created →
    order linked to invoice
    """
    order = Order.objects.create(
        total_amount=699,
        customer_info={"email": "a@test.com"},
    )

    mock_consumer = [
        mocker.Mock(
            value={
                "order_id": order.id,
                "payment_id": "pay_123",
                "total_amount": 699,
            }
        )
    ]

    mocker.patch(
        "apps.billing.worker.get_consumer",
        return_value=mock_consumer,
    )
    publish_mock = mocker.patch("apps.billing.worker.publish")
    mocker.patch("apps.billing.worker.push_order_update")
    mocker.patch(
        "apps.billing.worker.generate_invoice_pdf",
        return_value=os.path.join(
            settings.MEDIA_ROOT,
            "invoices/INV.pdf",
        ),
    )

    run_billing_worker()
    order.refresh_from_db()

    assert order.invoice is not None
    assert order.is_paid is False
    assert publish_mock.call_count >= 1
