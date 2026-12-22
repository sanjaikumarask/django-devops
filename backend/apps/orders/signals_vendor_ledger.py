from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.orders.models.vendor_order import VendorOrder
from apps.ledger.models import VendorLedger


@receiver(post_save, sender=VendorOrder)
def create_vendor_ledger_on_delivery(sender, instance, **kwargs):
    # Only when order is delivered
    if instance.status != VendorOrder.STATUS_DELIVERED:
        return

    # Idempotency: never double-create
    if VendorLedger.objects.filter(vendor_order=instance).exists():
        return

    # Use EXISTING fields (no recomputation)
    gross = instance.subtotal
    commission = instance.commission
    net = instance.vendor_earning

    # Safety check
    if not net or net <= 0:
        return

    VendorLedger.objects.create(
        vendor=instance.vendor,
        vendor_order=instance,
        gross_amount=gross,
        commission_amount=commission,
        net_amount=net,
        status=VendorLedger.STATUS_PENDING,
    )
