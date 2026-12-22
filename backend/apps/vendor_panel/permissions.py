# apps/vendor_panel/permissions.py

from rest_framework.permissions import BasePermission


class IsVendorUser(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and hasattr(user, "vendor")):
            return False
        vendor = user.vendor
        return bool(vendor.is_active and vendor.is_approved)
