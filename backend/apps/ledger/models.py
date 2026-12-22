# apps/ledger/models.py

from django.db import models
from apps.vendors.models import Vendor
from apps.orders.models.vendor_order import VendorOrder


class VendorLedger(models.Model):
    """
    Vendor-facing earnings ledger.
    Exactly ONE row per VendorOrder.
    """

    STATUS_PENDING = "PENDING"
    STATUS_SETTLED = "SETTLED"
    STATUS_FAILED = "FAILED"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_SETTLED, "Settled"),
        (STATUS_FAILED, "Failed"),
    ]

    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name="ledger_entries",
    )

    vendor_order = models.OneToOneField(
        VendorOrder,
        on_delete=models.CASCADE,
        related_name="ledger",
    )

    gross_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Order total before commission",
    )

    commission_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Platform commission",
    )

    net_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Amount payable to vendor",
    )

    status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )

    # ✅ ADMIN SETTLEMENT DATA
    settlement_reference = models.CharField(
        max_length=128,
        blank=True,
        null=True,
        help_text="Bank / UPI / NEFT reference",
    )

    failure_reason = models.TextField(
        blank=True,
        null=True,
        help_text="Reason if payout failed",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    settled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "vendor_ledger"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["vendor"]),
            models.Index(fields=["status"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.vendor.name} | {self.net_amount} | {self.status}"
