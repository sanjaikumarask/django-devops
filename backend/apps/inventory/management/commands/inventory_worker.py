from django.core.management.base import BaseCommand
from apps.inventory.worker import run_inventory_worker


class Command(BaseCommand):
    help = "Run Inventory Kafka worker"

    def handle(self, *args, **options):
        run_inventory_worker()
