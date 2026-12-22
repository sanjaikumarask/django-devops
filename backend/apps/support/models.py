from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL


class Ticket(models.Model):
    STATUS_CHOICES = [
        ("OPEN", "Open"),
        ("IN_PROGRESS", "In Progress"),
        ("WAITING", "Waiting on Customer"),
        ("RESOLVED", "Resolved"),
        ("CLOSED", "Closed"),
    ]

    CATEGORY_CHOICES = [
        ("ORDER", "Order Issues"),
        ("PAYMENT", "Payment Issues"),
        ("ACCOUNT", "Account Issues"),
        ("PRODUCT", "Product Questions"),
        ("OTHER", "Other"),
    ]

    PRIORITY_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("URGENT", "Urgent"),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="support_tickets"
    )

    category = models.CharField(
        max_length=20, choices=CATEGORY_CHOICES, default="OTHER"
    )

    attachment = models.FileField(
        upload_to="support/tickets/", null=True, blank=True
    )

    order = models.ForeignKey(
        "orders.Order",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="support_tickets",
    )

    subject = models.CharField(max_length=255)

    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="OPEN"
    )
    priority = models.CharField(
        max_length=20, choices=PRIORITY_CHOICES, default="MEDIUM"
    )

    assigned_to = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_tickets",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"#{self.id} {self.subject}"


class TicketMessage(models.Model):
    ticket = models.ForeignKey(
        Ticket, on_delete=models.CASCADE, related_name="messages"
    )

    sender = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="ticket_messages"
    )

    message = models.TextField()
    attachment = models.FileField(
        upload_to="support/", null=True, blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Msg {self.id} on Ticket #{self.ticket_id}"


class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=255)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_responded = models.BooleanField(default=False)

    def __str__(self):
        return f"From {self.name}: {self.subject}"
