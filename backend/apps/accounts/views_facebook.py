import uuid
import requests

from django.conf import settings
from django.shortcuts import redirect
from django.contrib.auth import get_user_model

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

REQUEST_TIMEOUT = 10


# =====================================================
# 1️⃣ START FACEBOOK LOGIN
# =====================================================
@api_view(["GET"])
@permission_classes([AllowAny])
def facebook_redirect(request):
    """
    Redirect user to Facebook OAuth consent screen
    """

    state = uuid.uuid4().hex
    request.session["facebook_oauth_state"] = state

    fb_url = (
        "https://www.facebook.com/v18.0/dialog/oauth"
        f"?client_id={settings.FB_CLIENT_ID}"
        f"&redirect_uri={settings.FB_REDIRECT_URI}"
        "&scope=email,public_profile"
        "&response_type=code"
        f"&state={state}"
    )

    return redirect(fb_url)


# =====================================================
# 2️⃣ FACEBOOK CALLBACK
# =====================================================
@api_view(["GET"])
@permission_classes([AllowAny])
def facebook_callback(request):
    """
    Facebook redirects here with ?code & ?state
    Backend exchanges code → token → profile → JWT
    """

    if request.GET.get("error"):
        return Response(
            {"error": request.GET.get("error")},
            status=status.HTTP_400_BAD_REQUEST,
        )

    code = request.GET.get("code")
    state = request.GET.get("state")

    if not code:
        return Response({"error": "Missing ?code"}, status=400)

    session_state = request.session.get("facebook_oauth_state")
    if not session_state or session_state != state:
        return Response({"error": "Invalid OAuth state"}, status=400)

    # 🔒 clear state after validation
    request.session.pop("facebook_oauth_state", None)

    # ---------------------------
    # Exchange code → access token
    # ---------------------------
    try:
        token_res = requests.get(
            "https://graph.facebook.com/v18.0/oauth/access_token",
            params={
                "client_id": settings.FB_CLIENT_ID,
                "client_secret": settings.FB_CLIENT_SECRET,
                "redirect_uri": settings.FB_REDIRECT_URI,
                "code": code,
            },
            timeout=REQUEST_TIMEOUT,
        ).json()
    except requests.RequestException:
        return Response(
            {"error": "Facebook token request failed"},
            status=502,
        )

    access_token = token_res.get("access_token")
    if not access_token:
        return Response(
            {"error": "Token exchange failed", "fb": token_res},
            status=400,
        )

    # ---------------------------
    # Fetch Facebook profile
    # ---------------------------
    try:
        profile = requests.get(
            "https://graph.facebook.com/me",
            params={
                "fields": "id,name,email",
                "access_token": access_token,
            },
            timeout=REQUEST_TIMEOUT,
        ).json()
    except requests.RequestException:
        return Response(
            {"error": "Facebook profile request failed"},
            status=502,
        )

    email = profile.get("email")
    fb_id = profile.get("id")

    if not email or not fb_id:
        return Response(
            {"error": "Facebook did not return email"},
            status=400,
        )

    username = f"fb_{fb_id}"

    user, created = User.objects.get_or_create(
        email=email,
        defaults={"username": username},
    )

    # 🔴 enforce username if user existed
    if not created and user.username != username:
        user.username = username
        user.save(update_fields=["username"])

    refresh = RefreshToken.for_user(user)

    return redirect(
        f"{settings.FRONTEND_URL}/oauth/callback"
        f"?access={refresh.access_token}&refresh={refresh}"
    )
