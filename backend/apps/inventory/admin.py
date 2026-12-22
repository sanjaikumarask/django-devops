from django.contrib import admin
from apps.inventory.models import Inventory, InventoryLog, InventoryReservation


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = (
        "product",
        "total_stock",
        "reserved_stock",
        "sold_stock",
        "available_stock",
        "updated_at",
    )
    search_fields = ("product__name", "product__sku")
    readonly_fields = ("updated_at",)

    def available_stock(self, obj):
        return obj.available_stock

    available_stock.short_description = "Available Stock"


@admin.register(InventoryReservation)
class InventoryReservationAdmin(admin.ModelAdmin):
    list_display = (
        "inventory",
        "order_id",
        "quantity",
        "status",
        "expires_at",
    )
    list_filter = ("status",)
    search_fields = ("order_id",)


@admin.register(InventoryLog)
class InventoryLogAdmin(admin.ModelAdmin):
    list_display = (
        "inventory",
        "change",
        "reason",
        "updated_by",
        "created_at",
    )
    search_fields = (
        "inventory__product__name",
        "inventory__product__sku",
    )
    readonly_fields = ("created_at",)
