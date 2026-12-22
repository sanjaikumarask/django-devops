from rest_framework.permissions import BasePermission


class IsVendorUser(BasePermission):
    """
    Allows access only to approved, verified, active vendors.
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if not hasattr(user, "vendor"):
            return False

        vendor = user.vendor

        return (
            vendor.is_active
            and vendor.is_approved
            and vendor.is_verified
        )
