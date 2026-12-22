from django.db import models
from django.core.exceptions import ValidationError


class VendorOrder(models.Model):
    """
    Vendor-specific portion of a customer Order.
    """

    # ============================
    # STATUS CONSTANTS
    # ============================

    STATUS_PLACED = "PLACED"
    STATUS_ACCEPTED = "ACCEPTED"
    STATUS_PACKED = "PACKED"

    STATUS_SHIPPING_REQUESTED = "SHIPPING_REQUESTED"
    STATUS_SHIPPED = "SHIPPED"
    STATUS_DELIVERED = "DELIVERED"

    STATUS_CANCELLED = "CANCELLED"

    STATUS_CHOICES = [
        (STATUS_PLACED, "Placed"),
        (STATUS_ACCEPTED, "Accepted"),
        (STATUS_PACKED, "Packed"),
        (STATUS_SHIPPING_REQUESTED, "Shipping Requested"),
        (STATUS_SHIPPED, "Shipped"),
        (STATUS_DELIVERED, "Delivered"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    # ============================
    # STATE MACHINE (CANONICAL)
    # ============================

    ALLOWED_TRANSITIONS = {
        STATUS_PLACED: {
            STATUS_ACCEPTED,
            STATUS_CANCELLED,
        },
        STATUS_ACCEPTED: {
            STATUS_PACKED,
            STATUS_CANCELLED,
        },

        # 🔥 Critical fixes
        STATUS_PACKED: {
            STATUS_SHIPPING_REQUESTED,
            STATUS_SHIPPED,
            STATUS_CANCELLED,
        },
        STATUS_SHIPPING_REQUESTED: {
            STATUS_SHIPPED,
            STATUS_CANCELLED,
        },

        STATUS_SHIPPED: {
            STATUS_DELIVERED,
        },
        STATUS_DELIVERED: set(),
        STATUS_CANCELLED: set(),
    }

    # ============================
    # RELATIONS
    # ============================

    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.CASCADE,
        related_name="vendor_orders",
    )

    vendor = models.ForeignKey(
        "vendors.Vendor",
        on_delete=models.CASCADE,
        related_name="vendor_orders",
        db_index=True,
    )

    # ============================
    # STATE
    # ============================

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default=STATUS_PLACED,
        db_index=True,
    )

    # ============================
    # 💰 IMMUTABLE ACCOUNTING SNAPSHOT
    # ============================

    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    commission = models.DecimalField(max_digits=10, decimal_places=2)
    vendor_earning = models.DecimalField(max_digits=10, decimal_places=2)

    is_paid = models.BooleanField(default=False)

    # ============================
    # META
    # ============================

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["order", "vendor"],
                name="unique_vendor_order_per_order",
            )
        ]

    # ============================
    # HELPERS
    # ============================

    def __str__(self):
        return f"VendorOrder #{self.id} (Vendor {self.vendor_id})"

    def can_transition_to(self, new_status: str) -> bool:
        return new_status in self.ALLOWED_TRANSITIONS.get(self.status, set())

    @property
    def is_terminal(self) -> bool:
        return self.status in {
            self.STATUS_DELIVERED,
            self.STATUS_CANCELLED,
        }

    # ============================
    # VALIDATION (CRITICAL)
    # ============================

    def clean(self):
        if self.pk:
            original = VendorOrder.objects.get(pk=self.pk)
            if self.status != original.status:
                if not original.can_transition_to(self.status):
                    raise ValidationError(
                        f"Invalid status transition: "
                        f"{original.status} → {self.status}"
                    )

    # ============================
    # IMMUTABILITY ENFORCEMENT
    # ============================

    def save(self, *args, **kwargs):
        if self.pk:
            original = VendorOrder.objects.get(pk=self.pk)

            for field in {"subtotal", "commission", "vendor_earning"}:
                if getattr(self, field) != getattr(original, field):
                    raise ValidationError(
                        f"{field} is immutable and cannot be modified"
                    )

        self.full_clean()
        super().save(*args, **kwargs)
