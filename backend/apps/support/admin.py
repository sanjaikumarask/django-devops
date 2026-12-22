from django.contrib import admin
from .models import Ticket, TicketMessage


class TicketMessageInline(admin.TabularInline):
    model = TicketMessage
    extra = 0
    readonly_fields = ("sender", "message", "attachment", "created_at")
    can_delete = False


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "subject",
        "status",
        "priority",
        "user",
        "assigned_to",
        "updated_at",
    )
    list_filter = ("status", "priority")
    search_fields = ("subject", "user__username")
    ordering = ("-updated_at",)

    raw_id_fields = ("user", "assigned_to", "order")
    readonly_fields = ("created_at", "updated_at")

    inlines = [TicketMessageInline]

    list_editable = ("status", "priority", "assigned_to")


@admin.register(TicketMessage)
class TicketMessageAdmin(admin.ModelAdmin):
    list_display = ("id", "ticket", "sender", "created_at")
    ordering = ("-created_at",)
    raw_id_fields = ("ticket", "sender")
    readonly_fields = ("created_at",)
