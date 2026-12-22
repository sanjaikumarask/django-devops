from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from google.oauth2 import id_token
from google.auth.transport import requests

from apps.accounts.serializers import MyTokenObtainPairSerializer

User = get_user_model()


@api_view(["POST"])
@permission_classes([AllowAny])
def google_login(request):
    """
    Google One-Tap / Mobile login
    Frontend sends Google ID token as `access_token`
    """
    token = request.data.get("access_token")
    if not token:
        return Response(
            {"error": "Missing access_token"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    client_id = getattr(settings, "GOOGLE_CLIENT_ID", None) or None

    try:
        payload = id_token.verify_oauth2_token(
            token,
            requests.Request(),
            audience=client_id,
        )
    except Exception:
        return Response(
            {"error": "Invalid Google token"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    email = payload.get("email")
    sub = payload.get("sub")

    if not email or not sub:
        return Response(
            {"error": "Invalid Google payload"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    username = f"google_{sub}"

    user, _created = User.objects.get_or_create(
        email=email,
        defaults={"username": username},
    )

    refresh = MyTokenObtainPairSerializer.get_token(user)

    return Response(
        {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": {
                "id": user.id,
                "email": user.email,
                "username": user.username,
            },
        },
        status=status.HTTP_200_OK,
    )
