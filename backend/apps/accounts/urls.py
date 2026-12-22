from django.urls import path, include

from . import views_oauth, views_google
from .views_vendor_login import VendorLoginAPI
from .views_register import RegisterView
from .views_profile import UserProfileView



urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("profile/", UserProfileView.as_view(), name="profile"),
    # ======================
    # FACEBOOK OAUTH
    # ======================
    path(
        "oauth/facebook/redirect/",
        views_oauth.facebook_redirect,
        name="facebook_redirect",              # ✅ FIX
    ),
    path(
        "oauth/facebook/callback/",
        views_oauth.facebook_callback,
        name="facebook_callback",              # ✅ FIX
    ),

    # ======================
    # GOOGLE OAUTH
    # ======================
    path(
        "oauth/google/redirect/",
        views_oauth.google_redirect,
        name="google_redirect",
    ),
    path(
        "oauth/google/callback/",
        views_oauth.google_callback,
        name="google_callback",
    ),

    # Google login (legacy)
    path(
        "google/login/",
        views_google.google_login,
        name="google_login",
    ),

    path(
        "vendor/login/",
        VendorLoginAPI.as_view(),
        name="vendor-login",
    ),

    # ======================
    # DJ-REST-AUTH (Password Reset, etc.)
    # ======================
    path("", include("dj_rest_auth.urls")),
]
