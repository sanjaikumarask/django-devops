# apps/orders/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Order

@receiver(post_save, sender=Order)
def order_created_signal(sender, instance, created, **kwargs):
    # Kafka + notifications are handled in API layer
    return
