import pytest
from django.urls import reverse

@pytest.mark.django_db
def test_admin_vendor_list(auth_admin_client, vendor):
    res = auth_admin_client.get(
        reverse("adminpanel:admin-vendors")
    )
    assert res.status_code == 200


@pytest.mark.django_db
def test_admin_approve_vendor(auth_admin_client, vendor):
    res = auth_admin_client.post(
        reverse(
            "adminpanel:admin-approve-vendor",
            args=[vendor.id],
        )
    )
    assert res.status_code == 200
    vendor.refresh_from_db()
    assert vendor.is_approved is True


@pytest.mark.django_db
def test_admin_reject_vendor(auth_admin_client, vendor):
    res = auth_admin_client.post(
        reverse(
            "adminpanel:admin-reject-vendor",
            args=[vendor.id],
        )
    )
    assert res.status_code == 200
    vendor.refresh_from_db()
    assert vendor.is_active is False
