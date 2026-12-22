import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_admin_system_stats(auth_admin_client):
    res = auth_admin_client.get(
        reverse("adminpanel:admin-system-stats")
    )
    assert res.status_code == 200
