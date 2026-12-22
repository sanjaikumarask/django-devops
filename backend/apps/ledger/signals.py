# apps/ledger/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.timezone import now

from apps.ledger.models import VendorLedger


@receiver(post_save, sender=VendorLedger)
def mark_vendor_order_paid(sender, instance, created, **kwargs):
    """
    When admin settles a vendor payout,
    mark the VendorOrder as paid.
    """

    if instance.status == VendorLedger.STATUS_SETTLED:
        vendor_order = instance.vendor_order

        if not vendor_order.is_paid:
            vendor_order.is_paid = True
            vendor_order.save(update_fields=["is_paid"])
