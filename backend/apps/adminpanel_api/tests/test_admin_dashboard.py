import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_admin_dashboard_api(auth_admin_client):
    response = auth_admin_client.get(
        reverse("adminpanel:admin-dashboard")
    )
    assert response.status_code == 200
