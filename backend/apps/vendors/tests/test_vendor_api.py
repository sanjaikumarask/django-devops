import pytest
from django.urls import reverse
from apps.vendors.models import Vendor


@pytest.mark.django_db
def test_vendor_signup_api(auth_client):
    res = auth_client.post(
        reverse("vendor-signup"),
        {
            "name": "API Vendor",
            "email": "api@test.com",
            "phone": "999",
        },
        format="json",
    )

    assert res.status_code == 201
    assert Vendor.objects.count() == 1


@pytest.mark.django_db
def test_vendor_me_api(auth_client, vendor_user):
    res = auth_client.get(reverse("vendor-me"))
    assert res.status_code == 200
    assert res.data["name"] == vendor_user.vendor.name


@pytest.mark.django_db
def test_vendor_me_api_no_vendor(auth_client):
    res = auth_client.get(reverse("vendor-me"))
    assert res.status_code == 404
