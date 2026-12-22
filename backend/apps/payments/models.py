# apps/payments/models.py

from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator
from django.db.models import Q


# ======================================================
# SETTLEMENT BATCH (Platform → Vendor)
# ======================================================
class SettlementBatch(models.Model):
    STATUS_PENDING = "PENDING"
    STATUS_PROCESSING = "PROCESSING"
    STATUS_PAID = "PAID"
    STATUS_FAILED = "FAILED"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_PROCESSING, "Processing"),
        (STATUS_PAID, "Paid"),
        (STATUS_FAILED, "Failed"),
    ]

    period_start = models.DateField()
    period_end = models.DateField()

    status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )

    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    executed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "payments_settlement_batch"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Settlement {self.id} ({self.period_start} → {self.period_end})"


# ======================================================
# PAYMENT (Order → Platform)
# ======================================================
class Payment(models.Model):
    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.CASCADE,
        related_name="payments",
    )

    gateway = models.CharField(max_length=32, default="RAZORPAY")

    gateway_order_id = models.CharField(
        max_length=128, null=True, blank=True, db_index=True
    )

    gateway_payment_id = models.CharField(
        max_length=128, null=True, blank=True, db_index=True
    )

    method = models.CharField(max_length=32, null=True, blank=True)
    payer_email = models.EmailField(null=True, blank=True)

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    refunded_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    STATUS_PENDING = "PENDING"
    STATUS_SUCCESS = "SUCCESS"
    STATUS_FAILED = "FAILED"
    STATUS_REFUNDED = "REFUNDED"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_SUCCESS, "Success"),
        (STATUS_FAILED, "Failed"),
        (STATUS_REFUNDED, "Refunded"),
    ]

    status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
    )

    raw_payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "payments_payment"
        constraints = [
            models.UniqueConstraint(
                fields=["gateway", "gateway_payment_id"],
                condition=Q(gateway_payment_id__isnull=False),
                name="uniq_gateway_payment_id_not_null",
            )
        ]

    def refundable_amount(self):
        return max(self.amount - self.refunded_amount, Decimal("0.00"))

    def __str__(self):
        return f"Payment {self.id} | {self.status}"


# ======================================================
# REFUND (Platform → Customer)
# ======================================================
class Refund(models.Model):
    STATUS_PENDING = "PENDING"
    STATUS_SUCCESS = "SUCCESS"
    STATUS_FAILED = "FAILED"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_SUCCESS, "Success"),
        (STATUS_FAILED, "Failed"),
    ]

    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name="refunds",
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    reason = models.CharField(max_length=255)
    gateway_refund_id = models.CharField(max_length=128, null=True, blank=True)

    status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )

    raw_payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "payments_refund"


# ======================================================
# VENDOR PAYOUT (Platform → Vendor)
# ======================================================
class VendorPayout(models.Model):
    STATUS_PENDING = "PENDING"
    STATUS_PAID = "PAID"
    STATUS_ADJUSTED = "ADJUSTED"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_PAID, "Paid"),
        (STATUS_ADJUSTED, "Adjusted"),
    ]

    vendor = models.ForeignKey(
        "vendors.Vendor",
        on_delete=models.CASCADE,
        related_name="payouts",
    )

    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.CASCADE,
        related_name="vendor_payouts",
    )

    settlement_batch = models.ForeignKey(
        SettlementBatch,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="vendor_payouts",
    )

    gross_amount = models.DecimalField(max_digits=12, decimal_places=2)
    commission_amount = models.DecimalField(max_digits=12, decimal_places=2)
    net_amount = models.DecimalField(max_digits=12, decimal_places=2)

    status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "payments_vendor_payout"
        constraints = [
            models.UniqueConstraint(
                fields=["vendor", "order"],
                name="uniq_vendor_payout_per_order",
            )
        ]

    def __str__(self):
        return f"Payout {self.id} | {self.net_amount}"
