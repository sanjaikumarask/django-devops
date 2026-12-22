from django.db import models
from django.utils.timezone import now
from django.core.exceptions import ValidationError


class Shipment(models.Model):
    """
    Shipment represents the REAL shipping state.
    This model is the SOURCE OF TRUTH for logistics.
    """

    # ============================
    # STATUS CONSTANTS
    # ============================

    STATUS_CREATED = "CREATED"
    STATUS_REQUESTED = "REQUESTED"
    STATUS_SHIPPED = "SHIPPED"
    STATUS_DELIVERED = "DELIVERED"
    STATUS_RTO = "RTO"
    STATUS_CANCELLED = "CANCELLED"
    STATUS_FAILED = "FAILED"

    STATUS_CHOICES = [
        (STATUS_CREATED, "Created"),
        (STATUS_REQUESTED, "Requested"),
        (STATUS_SHIPPED, "Shipped"),
        (STATUS_DELIVERED, "Delivered"),
        (STATUS_RTO, "Returned to Origin"),
        (STATUS_CANCELLED, "Cancelled"),
        (STATUS_FAILED, "Failed"),
    ]

    TERMINAL_STATES = {
        STATUS_DELIVERED,
        STATUS_RTO,
        STATUS_CANCELLED,
    }


    # Enforced state machine
    ALLOWED_TRANSITIONS = {
        STATUS_CREATED: {STATUS_REQUESTED, STATUS_CANCELLED},
        STATUS_REQUESTED: {STATUS_SHIPPED, STATUS_FAILED, STATUS_CANCELLED},
        STATUS_SHIPPED: {STATUS_DELIVERED, STATUS_RTO},
        STATUS_FAILED: {STATUS_REQUESTED, STATUS_CANCELLED},
        STATUS_DELIVERED: set(),
        STATUS_RTO: set(),
        STATUS_CANCELLED: set(),
    }

    PROVIDER_SHIPROCKET = "SHIPROCKET"

    PROVIDER_CHOICES = [
        (PROVIDER_SHIPROCKET, "Shiprocket"),
    ]

    # ============================
    # RELATION
    # ============================

    vendor_order = models.OneToOneField(
        "orders.VendorOrder",
        related_name="shipment",
        on_delete=models.CASCADE,
    )

    # ============================
    # PROVIDER DATA
    # ============================

    provider = models.CharField(
        max_length=50,
        choices=PROVIDER_CHOICES,
        default=PROVIDER_SHIPROCKET,
    )

    shiprocket_order_id = models.CharField(
        max_length=64,
        null=True,
        blank=True,
        db_index=True,
    )

    shiprocket_shipment_id = models.CharField(
        max_length=64,
        null=True,
        blank=True,
        unique=True,
    )

    awb_code = models.CharField(
        max_length=64,
        null=True,
        blank=True,
        db_index=True,
    )

    courier_name = models.CharField(
        max_length=100,
        null=True,
        blank=True,
    )

    tracking_url = models.URLField(
        null=True,
        blank=True,
    )

    # ============================
    # STATE
    # ============================

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CREATED,
        db_index=True,
    )

    provider_status = models.CharField(
        max_length=100,
        null=True,
        blank=True,
    )

    error_message = models.TextField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(default=now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["vendor_order"],
                name="unique_shipment_per_vendor_order",
            )
        ]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["awb_code"]),
            models.Index(fields=["shiprocket_order_id"]),
        ]

    # ============================
    # STATE MANAGEMENT
    # ============================

    def can_transition_to(self, new_status: str) -> bool:
        return new_status in self.ALLOWED_TRANSITIONS.get(self.status, set())

    def transition_to(self, new_status: str, *, save=True):
        """
        Safely transition shipment AND sync VendorOrder.
        """
        if not self.can_transition_to(new_status):
            raise ValidationError(
                f"Invalid shipment transition {self.status} → {new_status}"
            )

        self.status = new_status

        # 🔥 Sync VendorOrder
        vo = self.vendor_order

        if new_status == self.STATUS_REQUESTED:
            vo.status = vo.STATUS_SHIPPING_REQUESTED

        elif new_status == self.STATUS_SHIPPED:
            vo.status = vo.STATUS_SHIPPED

        elif new_status == self.STATUS_DELIVERED:
            vo.status = vo.STATUS_DELIVERED

        elif new_status in {self.STATUS_CANCELLED, self.STATUS_FAILED}:
            vo.status = vo.STATUS_CANCELLED

        if save:
            vo.save(update_fields=["status"])
            self.save(update_fields=["status", "updated_at"])

    def __str__(self):
        return (
            f"Shipment #{self.id} | "
            f"VendorOrder #{self.vendor_order_id} | "
            f"{self.status}"
        )


class ShipmentEvent(models.Model):
    """
    Immutable shipment events.
    Used for webhook tracking and audits.
    """

    shipment = models.ForeignKey(
        Shipment,
        related_name="events",
        on_delete=models.CASCADE,
    )

    event_code = models.CharField(
        max_length=50,
        db_index=True,
    )

    event_message = models.TextField(blank=True)
    event_time = models.DateTimeField()
    raw_payload = models.JSONField()

    created_at = models.DateTimeField(default=now)

    class Meta:
        ordering = ["-event_time"]
        indexes = [
            models.Index(fields=["event_code"]),
            models.Index(fields=["event_time"]),
        ]

    def __str__(self):
        return f"ShipmentEvent {self.event_code} @ {self.event_time}"
