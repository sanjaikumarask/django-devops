import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError

from apps.vendors.models import Vendor


@pytest.mark.django_db
def test_vendor_created_successfully():
    User = get_user_model()
    user = User.objects.create_user(
        username="vendoruser",
        password="pass1234",
        email="vendor@test.com",
    )

    vendor = Vendor.objects.create(
        owner=user,
        name="Test Vendor",
        email="vendor@test.com",
        phone="9999999999",
    )

    assert vendor.owner == user
    assert vendor.slug == "test-vendor"


@pytest.mark.django_db
def test_vendor_slug_is_unique():
    User = get_user_model()

    u1 = User.objects.create_user("u1", password="pass")
    u2 = User.objects.create_user("u2", password="pass")

    v1 = Vendor.objects.create(
        owner=u1,
        name="Same Vendor",
        email="a@test.com",
        phone="1",
    )
    v2 = Vendor.objects.create(
        owner=u2,
        name="Same Vendor",
        email="b@test.com",
        phone="2",
    )

    assert v1.slug != v2.slug
    assert v2.slug.startswith("same-vendor-")


@pytest.mark.django_db
def test_user_cannot_have_multiple_vendors():
    User = get_user_model()
    user = User.objects.create_user("user", password="pass")

    Vendor.objects.create(
        owner=user,
        name="Vendor One",
        email="a@test.com",
        phone="1",
    )

    with pytest.raises(IntegrityError):
        Vendor.objects.create(
            owner=user,
            name="Vendor Two",
            email="b@test.com",
            phone="2",
        )


@pytest.mark.django_db
def test_is_shipping_ready_logic():
    User = get_user_model()
    user = User.objects.create_user("shipper", password="pass")

    vendor = Vendor.objects.create(
        owner=user,
        name="Shipping Vendor",
        email="s@test.com",
        phone="123",
        is_active=True,
        is_approved=True,
        pickup_location_code="PKP123",
    )

    assert vendor.is_shipping_ready() is True

    vendor.pickup_location_code = ""
    vendor.save()
    assert vendor.is_shipping_ready() is False
