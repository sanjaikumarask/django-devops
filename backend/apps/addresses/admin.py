from django.contrib import admin
from .models import Address

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'full_name', 'phone_number', 'city', 'state', 'is_default')
    list_filter = ('state', 'city', 'is_default', 'address_type')
    search_fields = ('full_name', 'phone_number', 'user__username', 'user__email', 'address_line1', 'city')
    raw_id_fields = ('user',)
