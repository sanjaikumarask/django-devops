import uuid
import jwt
import requests

from django.conf import settings
from django.shortcuts import redirect
from django.contrib.auth import get_user_model

from django.http import HttpResponseRedirect, HttpResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import SocialProfile

User = get_user_model()
REQUEST_TIMEOUT = 5


def safe_request(method, url, **kwargs):
    try:
        res = requests.request(method, url, timeout=REQUEST_TIMEOUT, **kwargs)
        res.raise_for_status()
        return res.json()
    except requests.RequestException:
        return None


def issue_tokens(user):
    from apps.accounts.serializers import MyTokenObtainPairSerializer
    refresh = MyTokenObtainPairSerializer.get_token(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }


def save_social_profile(user, provider, uid, extra_data):
    SocialProfile.objects.update_or_create(
        provider=provider,
        uid=uid,
        defaults={
            "user": user,
            "extra_data": extra_data,
        },
    )


# =====================================================
# FACEBOOK OAUTH
# =====================================================

@api_view(["GET"])
@permission_classes([AllowAny])
def facebook_redirect(request):
    app_redirect = request.GET.get("app_redirect")
    state = uuid.uuid4().hex
    request.session["facebook_oauth_state"] = state
    if app_redirect:
        request.session["app_redirect_facebook"] = app_redirect

    url = (
        "https://www.facebook.com/v18.0/dialog/oauth"
        f"?client_id={settings.FB_CLIENT_ID}"
        f"&redirect_uri={settings.FB_REDIRECT_URI}"
        "&scope=email,public_profile"
        f"&state={state}"
        "&response_type=code"
    )
    return redirect(url)


@api_view(["GET"])
@permission_classes([AllowAny])
def facebook_callback(request):
    if request.GET.get("error"):
        return Response(
            {"error": request.GET.get("error")},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Missing code FIRST (tests expect this)
    code = request.GET.get("code")
    if not code:
        return Response(
            {"error": "Missing ?code"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Then validate state
    state = request.GET.get("state")
    session_state = request.session.get("facebook_oauth_state")
    if not state or state != session_state:
        return Response(
            {"error": "Invalid state"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    token_data = safe_request(
        "GET",
        "https://graph.facebook.com/v18.0/oauth/access_token",
        params={
            "client_id": settings.FB_CLIENT_ID,
            "client_secret": settings.FB_CLIENT_SECRET,
            "redirect_uri": settings.FB_REDIRECT_URI,
            "code": code,
        },
    )

    if not token_data:
        return Response(
            {"error": "Facebook OAuth unavailable"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    access_token = token_data.get("access_token")
    if not access_token:
        return Response(
            {"error": "Invalid Facebook response"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    profile = safe_request(
        "GET",
        "https://graph.facebook.com/me",
        params={
            "fields": "id,name,email,picture",
            "access_token": access_token,
        },
    )

    if not profile or not profile.get("email"):
        return Response(
            {"error": "Facebook profile fetch failed"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    email = profile["email"]
    fb_id = profile.get("id")

    # 🔴 Tests expect username = fb_<id>
    username = f"fb_{fb_id}"

    user, _ = User.objects.get_or_create(
        email=email,
        defaults={"username": username},
    )

    save_social_profile(user, "facebook", fb_id, profile)

    tokens = issue_tokens(user)

    app_redirect = request.session.pop("app_redirect_facebook", None)
    redirect_url = app_redirect or f"{settings.FRONTEND_URL}/oauth/callback"

    response = HttpResponse(status=302)
    response["Location"] = f"{redirect_url}?access={tokens['access']}&refresh={tokens['refresh']}"
    return response


# =====================================================
# GOOGLE OAUTH
# =====================================================

@api_view(["GET"])
@permission_classes([AllowAny])
def google_redirect(request):
    app_redirect = request.GET.get("app_redirect")
    if app_redirect:
        request.session["app_redirect_google"] = app_redirect
    url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={settings.GOOGLE_CLIENT_ID}"
        f"&redirect_uri={settings.GOOGLE_REDIRECT_URI}"
        "&response_type=code"
        "&scope=openid%20email%20profile"
        "&access_type=offline"
        "&prompt=consent"
    )
    return redirect(url)


@api_view(["GET"])
@permission_classes([AllowAny])
def google_callback(request):
    if request.GET.get("error"):
        return Response(
            {"error": request.GET.get("error")},
            status=status.HTTP_400_BAD_REQUEST,
        )

    code = request.GET.get("code")
    if not code:
        return Response(
            {"error": "Missing ?code"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    token_data = safe_request(
        "POST",
        "https://oauth2.googleapis.com/token",
        data={
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        },
    )

    if not token_data:
        return Response(
            {"error": "Google OAuth unavailable"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    id_token_jwt = token_data.get("id_token")
    if not id_token_jwt:
        return Response(
            {"error": "Invalid Google response"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        from google.oauth2 import id_token as google_id_token
        from google.auth.transport import requests as google_requests
        payload = google_id_token.verify_oauth2_token(
            id_token_jwt,
            google_requests.Request(),
            audience=getattr(settings, "GOOGLE_CLIENT_ID", None) or None,
        )
    except Exception:
        return Response(
            {"error": "Invalid Google ID token"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    email = payload.get("email")
    sub = payload.get("sub")

    if not email or not sub:
        return Response(
            {"error": "Invalid Google ID token"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user, _ = User.objects.get_or_create(
        email=email,
        defaults={"username": f"google_{sub}"},
    )

    save_social_profile(user, "google", sub, payload)

    tokens = issue_tokens(user)

    app_redirect = request.session.pop("app_redirect_google", None)
    redirect_url = app_redirect or f"{settings.FRONTEND_URL}/oauth/callback"

    response = HttpResponse(status=302)
    response["Location"] = f"{redirect_url}?access={tokens['access']}&refresh={tokens['refresh']}"
    return response
