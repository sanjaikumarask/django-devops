from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.utils.timezone import now

User = get_user_model()


class Order(models.Model):
    """
    CUSTOMER-LEVEL ORDER
    One Order → many VendorOrders → many OrderItems
    """

    # ==================================================
    # ORDER STATUS (BUSINESS LIFECYCLE)
    # ==================================================
    STATUS_DRAFT = "DRAFT"          # 🔒 checkout created
    STATUS_CREATED = "CREATED"      # 🔒 payment initiated
    STATUS_CONFIRMED = "CONFIRMED"  # 🔒 payment success
    STATUS_COMPLETED = "COMPLETED"  # 🔒 delivered
    STATUS_FAILED = "FAILED"        # 🔒 payment failed
    STATUS_CANCELLED = "CANCELLED"  # 🔒 user/admin cancelled
    STATUS_REFUNDED = "REFUNDED"    # 🔒 refunded

    ORDER_STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_CREATED, "Created"),
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_FAILED, "Failed"),
        (STATUS_CANCELLED, "Cancelled"),
        (STATUS_REFUNDED, "Refunded"),
    ]

    # ==================================================
    # PAYMENT STATUS
    # ==================================================
    PAYMENT_PENDING = "PENDING"
    PAYMENT_PAID = "PAID"
    PAYMENT_FAILED = "FAILED"
    PAYMENT_REFUNDED = "REFUNDED"
    PAYMENT_PARTIALLY_REFUNDED = "PARTIALLY_REFUNDED"

    PAYMENT_STATUS_CHOICES = [
        (PAYMENT_PENDING, "Pending"),
        (PAYMENT_PAID, "Paid"),
        (PAYMENT_FAILED, "Failed"),
        (PAYMENT_REFUNDED, "Refunded"),
        (PAYMENT_PARTIALLY_REFUNDED, "Partially Refunded"),
    ]

    # ==================================================
    # DELIVERY STATUS (CUSTOMER VIEW)
    # ==================================================
    DELIVERY_NOT_SHIPPED = "NOT_SHIPPED"
    DELIVERY_SHIPPED = "SHIPPED"
    DELIVERY_IN_TRANSIT = "IN_TRANSIT"
    DELIVERY_DELIVERED = "DELIVERED"
    DELIVERY_CANCELLED = "CANCELLED"
    DELIVERY_RTO = "RTO"

    DELIVERY_STATUS_CHOICES = [
        (DELIVERY_NOT_SHIPPED, "Not Shipped"),
        (DELIVERY_SHIPPED, "Shipped"),
        (DELIVERY_IN_TRANSIT, "In Transit"),
        (DELIVERY_DELIVERED, "Delivered"),
        (DELIVERY_CANCELLED, "Cancelled"),
        (DELIVERY_RTO, "Returned"),
    ]

    # ==================================================
    # RELATIONSHIPS
    # ==================================================
    user = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="orders",
    )
    guest_id = models.CharField(max_length=64, null=True, blank=True)

    # ==================================================
    # FINANCIALS
    # ==================================================
    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        default=0,
    )

    # Snapshot of customer data (address, phone, etc.)
    customer_info = models.JSONField(default=dict)

    # ==================================================
    # STATES
    # ==================================================
    order_status = models.CharField(
        max_length=20,
        choices=ORDER_STATUS_CHOICES,
        default=STATUS_DRAFT,   # 🔒 IMPORTANT
        db_index=True,
    )

    payment_status = models.CharField(
        max_length=30,
        choices=PAYMENT_STATUS_CHOICES,
        default=PAYMENT_PENDING,
        db_index=True,
    )

    delivery_status = models.CharField(
        max_length=20,
        choices=DELIVERY_STATUS_CHOICES,
        default=DELIVERY_NOT_SHIPPED,
        db_index=True,
    )

    # External payment reference
    payment_id = models.CharField(max_length=64, null=True, blank=True)

    # Background workers
    notification_sent = models.BooleanField(default=False)

    # ==================================================
    # TIMESTAMPS
    # ==================================================
    created_at = models.DateTimeField(default=now)
    updated_at = models.DateTimeField(auto_now=True)

    # ==================================================
    # STATE MACHINE (GUARD RAILS)
    # ==================================================
    ALLOWED_TRANSITIONS = {
        STATUS_DRAFT: {STATUS_CREATED, STATUS_CANCELLED},
        STATUS_CREATED: {STATUS_CONFIRMED, STATUS_FAILED},
        STATUS_CONFIRMED: {STATUS_COMPLETED, STATUS_REFUNDED},
        STATUS_COMPLETED: set(),
        STATUS_FAILED: set(),
        STATUS_CANCELLED: set(),
        STATUS_REFUNDED: set(),
    }

    def can_transition_to(self, new_status: str) -> bool:
        return new_status in self.ALLOWED_TRANSITIONS.get(
            self.order_status, set()
        )

    # ==================================================
    # HARD SAFETY RULES
    # ==================================================
    def save(self, *args, **kwargs):
        # 🔒 Paid orders cannot be DRAFT / CREATED
        if self.payment_status == self.PAYMENT_PAID:
            if self.order_status not in {
                self.STATUS_CONFIRMED,
                self.STATUS_COMPLETED,
            }:
                raise ValueError(
                    "Paid order must be CONFIRMED or COMPLETED"
                )

        super().save(*args, **kwargs)

    # ==================================================
    # HELPERS
    # ==================================================
    @property
    def is_paid(self) -> bool:
        return self.payment_status == self.PAYMENT_PAID

    @property
    def is_refunded(self) -> bool:
        return self.payment_status in {
            self.PAYMENT_REFUNDED,
            self.PAYMENT_PARTIALLY_REFUNDED,
        }

    @property
    def is_completed(self) -> bool:
        return self.order_status == self.STATUS_COMPLETED

    def __str__(self):
        return f"Order #{self.id}"


# =====================================================================
# ORDER ITEM
# =====================================================================

class OrderItem(models.Model):
    """
    PRODUCT LINE ITEM
    Belongs to ONE VendorOrder
    """

    ITEM_PLACED = "PLACED"
    ITEM_ACCEPTED = "ACCEPTED"
    ITEM_PACKED = "PACKED"
    ITEM_SHIPPED = "SHIPPED"
    ITEM_CANCELLED = "CANCELLED"

    ITEM_STATUS_CHOICES = [
        (ITEM_PLACED, "Placed"),
        (ITEM_ACCEPTED, "Accepted"),
        (ITEM_PACKED, "Packed"),
        (ITEM_SHIPPED, "Shipped"),
        (ITEM_CANCELLED, "Cancelled"),
    ]

    # ==================================================
    # RELATIONSHIPS
    # ==================================================
    order = models.ForeignKey(
        "orders.Order",
        related_name="items",
        on_delete=models.CASCADE,
    )

    # Vendor split (nullable for migration safety)
    vendor_order = models.ForeignKey(
        "orders.VendorOrder",
        related_name="items",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )

    product = models.ForeignKey(
        "products.Product",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )

    # ==================================================
    # SNAPSHOTS (IMMUTABLE)
    # ==================================================
    sku = models.CharField(max_length=64)
    name = models.CharField(max_length=255)

    price = models.DecimalField(max_digits=10, decimal_places=2)
    qty = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    # ==================================================
    # ITEM STATE
    # ==================================================
    status = models.CharField(
        max_length=16,
        choices=ITEM_STATUS_CHOICES,
        default=ITEM_PLACED,
        db_index=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.name} x {self.qty} ({self.status})"
