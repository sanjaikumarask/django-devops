import pytest
from django.urls import reverse
from rest_framework.test import APIClient


@pytest.fixture
def client():
    return APIClient()


@pytest.mark.django_db
def test_facebook_redirect_sets_state_and_redirects(client, settings):
    settings.FB_CLIENT_ID = "fb-client"
    settings.FB_REDIRECT_URI = "http://backend/facebook/callback"

    response = client.get(
        reverse("accounts:facebook_redirect")  # ✅ FIX
    )

    assert response.status_code == 302
    assert "facebook.com" in response.url

    session = client.session
    assert "facebook_oauth_state" in session


@pytest.mark.django_db
def test_facebook_callback_missing_code(client):
    response = client.get(
        reverse("accounts:facebook_callback")  # ✅ FIX
    )

    assert response.status_code == 400
    assert response.data["error"] == "Missing ?code"


@pytest.mark.django_db
def test_facebook_callback_success(client, settings, monkeypatch):
    settings.FB_CLIENT_ID = "fb-client"
    settings.FB_CLIENT_SECRET = "fb-secret"
    settings.FB_REDIRECT_URI = "http://backend/facebook/callback"
    settings.FRONTEND_URL = "http://frontend"

    # Mock session state
    session = client.session
    session["facebook_oauth_state"] = "validstate"
    session.save()

    def mock_safe_request(method, url, **kwargs):
        if "oauth/access_token" in url:
            return {"access_token": "fb-access"}
        if "graph.facebook.com/me" in url:
            return {
                "id": "fb123",
                "email": "fb@example.com",
                "name": "FB User",
            }

    monkeypatch.setattr(
        "apps.accounts.views_oauth.safe_request",
        mock_safe_request
    )

    response = client.get(
        reverse("accounts:facebook_callback"),  # ✅ FIX
        {"code": "validcode", "state": "validstate"},
    )

    assert response.status_code == 302
    assert "access=" in response["Location"]
    assert "refresh=" in response["Location"]
