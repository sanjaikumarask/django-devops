from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework import exceptions

class OptionalJWTAuthentication(JWTAuthentication):
    """
    If the token is invalid or expired, gracefully degrade to AnonymousUser
    instead of raising a 401 AuthenticationFailed.
    This helps in guest scenarios where a stale token might be present in AsyncStorage.
    """
    def authenticate(self, request):
        try:
            return super().authenticate(request)
        except (exceptions.AuthenticationFailed, exceptions.NotAuthenticated):
            return None

def get_uid(request):
    """
    Identifies the user/guest ID from the request.
    Priority:
    1. Authenticated user ID (prevents guest_id spoofing & stale header collisions)
    2. X-guest-id header (various casings)
    3. HTTP_X_GUEST_ID (Meta)
    4. request.data.guest_id
    5. request.query_params.guest_id / request.GET.get("guest_id")
    """
    user = getattr(request, "user", None)
    if user and getattr(user, "is_authenticated", False):
        return str(user.id)

    # Headers (some proxies lowercase them)
    headers = getattr(request, "headers", {}) or {}
    guest_id = (
        headers.get("x-guest-id")
        or headers.get("X-Guest-ID")
        or headers.get("X-guest-id")
    )
    if guest_id:
        return guest_id

    # Meta
    meta = getattr(request, "META", {}) or {}
    guest_id = meta.get("HTTP_X_GUEST_ID")
    if guest_id:
        return guest_id

    # Body
    data = getattr(request, "data", None)
    if isinstance(data, dict):
        guest_id = data.get("guest_id")
        if guest_id:
            return guest_id

    # Query Params
    query_params = getattr(request, "query_params", None)
    if query_params is None:
        query_params = getattr(request, "GET", {}) or {}
    guest_id = query_params.get("guest_id")
    if guest_id:
        return guest_id

    return None
