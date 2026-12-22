# apps/payments/services/payout_service.py

from decimal import Decimal
from collections import defaultdict

from django.db import transaction
from django.apps import apps
from django.core.exceptions import ValidationError

from apps.payments.models import Payment


@transaction.atomic
def create_vendor_payouts(*, payment: Payment):
    """
    Create vendor payouts AFTER payment success.

    Guarantees:
    - One payout per vendor per order
    - Idempotent (vendor + order)
    - Snapshot-based accounting
    - VendorPayout represents LIABILITY (not cash)
    """

    if payment.status != Payment.STATUS_SUCCESS:
        raise ValidationError(
            "Vendor payouts can only be created for SUCCESS payments"
        )

    VendorPayout = apps.get_model("payments", "VendorPayout")
    order = payment.order

    # 🔁 Global idempotency guard
    if VendorPayout.objects.filter(order=order).exists():
        return

    # -------------------------------------------------
    # 1️⃣ GROUP ORDER ITEMS BY VENDOR
    # -------------------------------------------------
    vendor_totals = defaultdict(Decimal)

    for item in order.items.select_related("product__vendor"):
        vendor = item.product.vendor
        vendor_totals[vendor] += (item.qty * item.price)

    # -------------------------------------------------
    # 2️⃣ CREATE PAYOUT PER VENDOR
    # -------------------------------------------------
    COMMISSION_RATE = Decimal("0.10")  # move to config later

    for vendor, gross in vendor_totals.items():
        gross = gross.quantize(Decimal("0.01"))
        commission = (gross * COMMISSION_RATE).quantize(Decimal("0.01"))
        net = gross - commission

        VendorPayout.objects.create(
            vendor=vendor,
            order=order,
            gross_amount=gross,
            commission_amount=commission,
            net_amount=net,
            status=VendorPayout.STATUS_PENDING,
        )
