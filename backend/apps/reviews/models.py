from django.db import models
from django.contrib.auth import get_user_model
from apps.products.models import Product
from apps.orders.models import Order

User = get_user_model()


class Review(models.Model):
    RATING_CHOICES = [(i, i) for i in range(1, 6)]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reviews")

    # ✅ TEMPORARILY allow null to fix migration
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="reviews",
        null=True,
        blank=True,
    )

    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES)
    comment = models.TextField(blank=True)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "user", "order"],
                name="unique_review_per_product_per_order",
            )
        ]

    def __str__(self):
        return f"{self.user} → {self.product} ({self.rating})"
