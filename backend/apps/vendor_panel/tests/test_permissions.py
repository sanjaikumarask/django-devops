import pytest
from apps.vendor_panel.permissions import IsVendorUser


@pytest.mark.django_db
def test_is_vendor_user_true(vendor_user):
    perm = IsVendorUser()
    req = type("Req", (), {"user": vendor_user})
    assert perm.has_permission(req, None)


@pytest.mark.django_db
def test_is_vendor_user_false(db):
    from django.contrib.auth import get_user_model
    User = get_user_model()

    user = User.objects.create_user(
        username="normaluser",
        email="user@test.com",
        password="pass1234",
    )

    perm = IsVendorUser()
    req = type("Req", (), {"user": user})
    assert not perm.has_permission(req, None)


@pytest.mark.django_db
def test_unapproved_vendor_is_denied(vendor_user):
    vendor_user.vendor.is_approved = False
    vendor_user.vendor.save(update_fields=["is_approved"])

    req = type("Req", (), {"user": vendor_user})

    assert not IsVendorUser().has_permission(req, None)


@pytest.mark.django_db
def test_inactive_vendor_is_denied(vendor_user):
    vendor_user.vendor.is_active = False
    vendor_user.vendor.save(update_fields=["is_active"])

    req = type("Req", (), {"user": vendor_user})

    assert not IsVendorUser().has_permission(req, None)
