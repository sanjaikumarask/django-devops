from decimal import Decimal

from apps.orders.models import Order, VendorOrder
from apps.payments.models import VendorPayout


# ======================================================
# VENDOR ORDER
# ======================================================
def create_valid_vendor_order(
    vendor,
    status=VendorOrder.STATUS_PACKED,
    total=Decimal("100.00"),
):
    """
    Creates a FULLY VALID Order + VendorOrder.
    """

    order = Order.objects.create(
        total_amount=total,
    )

    return VendorOrder.objects.create(
        vendor=vendor,
        order=order,
        status=status,
        subtotal=total,
        commission=Decimal("10.00"),
        vendor_earning=total - Decimal("10.00"),
    )


# ======================================================
# VENDOR PAYOUT
# ======================================================
def create_valid_vendor_payout(
    *,
    vendor,
    settlement_batch=None,
    status=VendorPayout.STATUS_PENDING,
    gross=Decimal("100.00"),
    commission=Decimal("10.00"),
):
    """
    Creates a FULLY VALID VendorPayout.
    """

    order = Order.objects.create(
        total_amount=gross,
    )

    net = gross - commission

    return VendorPayout.objects.create(
        vendor=vendor,
        order=order,
        settlement_batch=settlement_batch,
        gross_amount=gross,
        commission_amount=commission,
        net_amount=net,
        status=status,
    )
