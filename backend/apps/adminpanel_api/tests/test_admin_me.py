import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_admin_me_api(auth_admin_client):
    response = auth_admin_client.get("/api/admin/me/")
    assert response.status_code == 200
    assert response.data["is_staff"] is True