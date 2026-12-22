import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

from apps.accounts.models import SocialProfile

User = get_user_model()


@pytest.fixture
def client():
    return APIClient()


@pytest.mark.django_db
def test_google_callback_success(client, settings, monkeypatch):
    settings.GOOGLE_CLIENT_ID = "google-client"
    settings.GOOGLE_CLIENT_SECRET = "google-secret"
    settings.GOOGLE_REDIRECT_URI = "http://backend/google/callback"
    settings.FRONTEND_URL = "http://frontend"

    def mock_safe_request(method, url, **kwargs):
        return {"id_token": "fake.jwt.token"}

    monkeypatch.setattr(
        "apps.accounts.views_oauth.safe_request",
        mock_safe_request
    )

    monkeypatch.setattr(
        "google.oauth2.id_token.verify_oauth2_token",
        lambda *args, **kwargs: {
            "email": "google@example.com",
            "sub": "google-sub-123",
            "name": "Google User",
        },
    )

    response = client.get(
        reverse("accounts:google_callback"),
        {"code": "validcode"},
    )

    assert response.status_code == 302
    assert "access=" in response["Location"]

    user = User.objects.get(email="google@example.com")
    profile = SocialProfile.objects.get(user=user)

    assert profile.provider == "google"
    assert profile.uid == "google-sub-123"
