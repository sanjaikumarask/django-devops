import pytest
from django.urls import reverse

@pytest.mark.django_db
def test_admin_login_success(client, admin_user):
    res = client.post(
        reverse("adminpanel:admin-login"),
        {"username": "admin", "password": "adminpass"},
        format="json",
    )
    assert res.status_code == 200
    assert "access" in res.data
