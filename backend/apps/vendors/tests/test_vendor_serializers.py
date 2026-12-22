import pytest
from django.contrib.auth import get_user_model
from rest_framework.exceptions import ValidationError
from rest_framework.test import APIRequestFactory

from apps.vendors.serializers import VendorCreateSerializer
from apps.vendors.models import Vendor


@pytest.mark.django_db
def test_vendor_create_serializer_creates_vendor():
    User = get_user_model()
    user = User.objects.create_user("vendor", password="pass")

    request = APIRequestFactory().post("/")
    request.user = user

    serializer = VendorCreateSerializer(
        data={
            "name": "My Vendor",
            "description": "Test",
            "email": "v@test.com",
            "phone": "999",
        },
        context={"request": request},
    )

    assert serializer.is_valid()
    vendor = serializer.save()

    assert vendor.owner == user
    assert Vendor.objects.count() == 1

@pytest.mark.django_db
def test_vendor_create_serializer_blocks_duplicate_vendor():
    User = get_user_model()
    user = User.objects.create_user("vendor", password="pass")

    Vendor.objects.create(
        owner=user,
        name="Existing",
        email="a@test.com",
        phone="1",
    )

    request = APIRequestFactory().post("/")
    request.user = user

    serializer = VendorCreateSerializer(
        data={
            "name": "Another",
            "email": "b@test.com",
            "phone": "2",
        },
        context={"request": request},
    )

    assert serializer.is_valid()

    with pytest.raises(ValidationError):
        serializer.save()
