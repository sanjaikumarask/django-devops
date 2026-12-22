# apps/inventory/models.py

from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.utils.timezone import now

from apps.products.models import Product
from apps.vendors.models import Vendor

User = get_user_model()


class Inventory(models.Model):
    """
    Inventory per (product, vendor)
    SINGLE SOURCE OF TRUTH
    """

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="inventories",
    )
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name="inventories",
    )

    total_stock = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
    )
    reserved_stock = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
    )
    sold_stock = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "inventory_inventory"
        constraints = [
            models.UniqueConstraint(
                fields=["product", "vendor"],
                name="uniq_inventory_product_vendor",
            ),
            models.CheckConstraint(
                check=models.Q(
                    total_stock__gte=models.F("reserved_stock") + models.F("sold_stock")
                ),
                name="inventory_stock_math_valid",
            ),
        ]
        indexes = [
            models.Index(fields=["product", "vendor"]),
        ]

    @property
    def available_stock(self) -> int:
        """
        NEVER allow negative stock to leak to UI.
        """
        return max(
            self.total_stock - self.reserved_stock - self.sold_stock,
            0
        )

    def __str__(self):
        return (
            f"{self.product.name} | "
            f"{self.vendor.name} | "
            f"available={self.available_stock}"
        )


class InventoryReservation(models.Model):
    STATUS_RESERVED = "RESERVED"
    STATUS_RELEASED = "RELEASED"
    STATUS_SOLD = "SOLD"

    STATUS_CHOICES = [
        (STATUS_RESERVED, "Reserved"),
        (STATUS_RELEASED, "Released"),
        (STATUS_SOLD, "Sold"),
    ]

    inventory = models.ForeignKey(
        Inventory,
        on_delete=models.CASCADE,
        related_name="reservations",
    )

    order_id = models.CharField(max_length=64, db_index=True)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_RESERVED,
        db_index=True,
    )

    expires_at = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "inventory_reservation"
        constraints = [
            models.UniqueConstraint(
                fields=["inventory", "order_id"],
                condition=models.Q(status="RESERVED"),
                name="uniq_active_reservation_per_order_inventory",
            )
        ]
        indexes = [
            models.Index(fields=["expires_at"]),
        ]

    def is_expired(self) -> bool:
        return self.status == self.STATUS_RESERVED and self.expires_at <= now()

    def __str__(self):
        return f"{self.order_id} | {self.quantity} | {self.status}"


class InventoryLog(models.Model):
    """
    Immutable audit log.
    NEVER used for stock calculation.
    """

    inventory = models.ForeignKey(
        Inventory,
        on_delete=models.CASCADE,
        related_name="logs",
    )

    change = models.IntegerField(help_text="+ve = stock in, -ve = stock out")
    reason = models.CharField(max_length=255)

    reference_type = models.CharField(max_length=32, blank=True, null=True)
    reference_id = models.CharField(max_length=64, blank=True, null=True)

    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "inventory_log"
        ordering = ["-created_at"]

    def __str__(self):
        sign = "+" if self.change > 0 else ""
        return f"{self.inventory.product.name} ({sign}{self.change})"
