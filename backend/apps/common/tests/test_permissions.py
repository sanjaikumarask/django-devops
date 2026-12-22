# apps/common/tests/test_permissions.py

import pytest
from types import SimpleNamespace
from apps.common.permissions import IsVendor


@pytest.fixture
def permission():
    return IsVendor()


def make_user(**kwargs):
    return SimpleNamespace(**kwargs)


def test_vendor_has_permission(permission):
    user = make_user(
        is_authenticated=True,
        is_staff=False,
        vendor="V1",
    )
    request = SimpleNamespace(user=user)

    assert permission.has_permission(request, None) is True


def test_staff_denied(permission):
    user = make_user(
        is_authenticated=True,
        is_staff=True,
    )
    request = SimpleNamespace(user=user)

    assert permission.has_permission(request, None) is False


def test_anonymous_denied(permission):
    request = SimpleNamespace(user=None)
    assert permission.has_permission(request, None) is False


def test_object_permission_matches_vendor(permission):
    vendor = "V1"
    user = make_user(vendor=vendor)
    request = SimpleNamespace(user=user)
    obj = SimpleNamespace(vendor=vendor)

    assert permission.has_object_permission(request, None, obj) is True


def test_object_permission_mismatch(permission):
    user = make_user(vendor="V1")
    request = SimpleNamespace(user=user)
    obj = SimpleNamespace(vendor="V2")

    assert permission.has_object_permission(request, None, obj) is False
