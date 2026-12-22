import pytest
from django.core.files.base import ContentFile
from apps.billing.models import Invoice
from apps.orders.models import Order


@pytest.mark.django_db
def test_invoice_str_representation():
    order = Order.objects.create(
        total_amount=500,
        customer_info={"first_name": "A"},
    )

    invoice = Invoice.objects.create(
        order=order,
        invoice_id="INV-1001",
        amount=500,
        pdf_file=ContentFile(b"dummy", name="test.pdf"),
    )

    s = str(invoice)
    assert "INV-1001" in s
    assert f"{order.id}" in s


@pytest.mark.django_db
def test_invoice_creation_with_order_fk():
    order = Order.objects.create(
        total_amount=999,
        customer_info={"first_name": "John"},
    )

    pdf = ContentFile(b"dummy", name="invoice_test.pdf")

    invoice = Invoice.objects.create(
        order=order,
        invoice_id="INV-2001",
        amount=999,
        pdf_file=pdf,
    )

    assert invoice.order == order
    assert invoice.amount == 999
    assert invoice.pdf_file.name.endswith("invoice_test.pdf")


@pytest.mark.django_db
def test_invoice_unique_invoice_id_constraint():
    order1 = Order.objects.create(total_amount=100, customer_info={"first_name": "X"})
    order2 = Order.objects.create(total_amount=200, customer_info={"first_name": "Y"})

    Invoice.objects.create(
        order=order1,
        invoice_id="INV-3001",
        amount=100,
        pdf_file=ContentFile(b"x", name="x1.pdf"),
    )

    # second invoice with SAME invoice_id MUST fail
    with pytest.raises(Exception):
        Invoice.objects.create(
            order=order2,
            invoice_id="INV-3001",
            amount=200,
            pdf_file=ContentFile(b"x", name="x2.pdf"),
        )
