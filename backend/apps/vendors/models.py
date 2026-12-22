from django.conf import settings
from django.db import models
from django.utils.text import slugify


class Vendor(models.Model):
    # =========================
    # OWNERSHIP
    # =========================
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vendor",
        db_index=True,
    )

    # =========================
    # BUSINESS IDENTITY
    # =========================
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, editable=False)
    description = models.TextField(blank=True)

    # =========================
    # CONTACT
    # =========================
    email = models.EmailField()
    phone = models.CharField(max_length=20)

    # =========================
    # PICKUP / SHIPPING (CRITICAL FOR SHIPROCKET)
    # =========================
    pickup_location_code = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Shiprocket pickup location code"
    )

    pickup_address = models.TextField(
        blank=True,
        help_text="Pickup address registered with Shiprocket"
    )

    pickup_pincode = models.CharField(
        max_length=6,
        blank=True,
        help_text="Pickup pincode"
    )

    pickup_city = models.CharField(
        max_length=100,
        blank=True
    )

    pickup_state = models.CharField(
        max_length=100,
        blank=True
    )

    # =========================
    # PLATFORM STATUS (CRITICAL)
    # =========================
    is_active = models.BooleanField(default=True)
    is_approved = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)

    # =========================
    # COMPLIANCE (INDIA-READY)
    # =========================
    gst_number = models.CharField(max_length=32, blank=True)
    pan_number = models.CharField(max_length=16, blank=True)

    # =========================
    # AUDIT
    # =========================
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Vendor"
        verbose_name_plural = "Vendors"
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["is_active", "is_approved"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["owner"],
                name="unique_vendor_per_user",
            )
        ]

    def save(self, *args, **kwargs):
        """
        Generate unique slug once.
        Never regenerate on update.
        """
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1

            while Vendor.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)

    def is_shipping_ready(self) -> bool:
        """
        Hard gate before allowing shipment creation.
        """
        return bool(
            self.is_active
            and self.is_approved
            and self.pickup_location_code
        )

    def __str__(self):
        return f"{self.name} (ID: {self.id})"
