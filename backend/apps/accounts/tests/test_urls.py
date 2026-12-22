import pytest
from django.urls import resolve, reverse
from rest_framework.views import APIView

from apps.accounts import views_oauth
from apps.accounts.views_vendor_login import VendorLoginAPI


def test_facebook_redirect_url_resolves():
    url = reverse("accounts:facebook_redirect")
    resolver = resolve(url)

    assert resolver.func == views_oauth.facebook_redirect


def test_facebook_callback_url_resolves():
    url = reverse("accounts:facebook_callback")
    resolver = resolve(url)

    assert resolver.func == views_oauth.facebook_callback



def test_google_redirect_url_resolves():
    url = reverse("accounts:google_redirect")
    resolver = resolve(url)

    assert resolver.func == views_oauth.google_redirect


def test_google_callback_url_resolves():
    url = reverse("accounts:google_callback")
    resolver = resolve(url)

    assert resolver.func == views_oauth.google_callback


def test_vendor_login_url_resolves():
    url = reverse("accounts:vendor-login")
    resolver = resolve(url)

    assert resolver.func.view_class == VendorLoginAPI
