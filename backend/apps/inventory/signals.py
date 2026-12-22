from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.products.models import Product
from apps.inventory.models import Inventory


@receiver(post_save, sender=Product)
def ensure_inventory_exists(sender, instance, created, **kwargs):
    if not instance.vendor:
        return

    Inventory.objects.get_or_create(
        product=instance,
        vendor=instance.vendor,
        defaults={"total_stock": 0},
    )
