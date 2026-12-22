from rest_framework.permissions import BasePermission


class IsVendor(BasePermission):
    """
    Allows access only to authenticated vendor users.
    """

    def has_permission(self, request, view):
        user = getattr(request, "user", None)

        return bool(
            user
            and user.is_authenticated
            and hasattr(user, "vendor")
        )

    def has_object_permission(self, request, view, obj):
        """
        Object-level safety.
        Assumes obj has a `.vendor` attribute.
        """
        user = getattr(request, "user", None)

        return bool(
            user
            and hasattr(user, "vendor")
            and hasattr(obj, "vendor")
            and obj.vendor == user.vendor
        )
