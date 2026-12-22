import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory

from apps.vendors.models import Vendor
from apps.vendors.permissions import IsVendorUser


@pytest.mark.django_db
def test_is_vendor_user_permission_true():
    User = get_user_model()
    user = User.objects.create_user("vendor", password="pass")

    Vendor.objects.create(
        owner=user,
        name="Vendor",
        email="v@test.com",
        phone="123",
        is_active=True,
        is_approved=True,
        is_verified=True,
    )

    request = APIRequestFactory().get("/")
    request.user = user

    assert IsVendorUser().has_permission(request, None) is True


@pytest.mark.django_db
def test_is_vendor_user_permission_false_when_not_verified():
    User = get_user_model()
    user = User.objects.create_user("vendor", password="pass")

    Vendor.objects.create(
        owner=user,
        name="Vendor",
        email="v@test.com",
        phone="123",
        is_active=True,
        is_approved=True,
        is_verified=False,
    )

    request = APIRequestFactory().get("/")
    request.user = user

    assert IsVendorUser().has_permission(request, None) is False
