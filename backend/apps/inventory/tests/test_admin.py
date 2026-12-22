import pytest
from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model

from apps.inventory.admin import (
    InventoryAdmin,
    InventoryReservationAdmin,
    InventoryLogAdmin,
)
from apps.inventory.models import Inventory, InventoryReservation, InventoryLog

User = get_user_model()


@pytest.mark.django_db
def test_inventory_admin_register():
    site = AdminSite()
    admin = InventoryAdmin(Inventory, site)
    assert admin.list_display


@pytest.mark.django_db
def test_inventory_reservation_admin_register():
    site = AdminSite()
    admin = InventoryReservationAdmin(InventoryReservation, site)
    assert admin.list_display


@pytest.mark.django_db
def test_inventory_log_admin_register():
    site = AdminSite()
    admin = InventoryLogAdmin(InventoryLog, site)
    assert admin.list_display
