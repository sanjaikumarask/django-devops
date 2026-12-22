import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

from apps.vendors.models import Vendor

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def vendor_user(db):
    user = User.objects.create_user(
        username="vendor1",
        email="vendor@test.com",
        password="pass1234",
    )

    # ✅ REQUIRED BY DB SCHEMA
    vendor = Vendor.objects.create(
        owner=user,
        name="Test Vendor",
        is_active=True,
        is_approved=True,
    )

    # Runtime expects request.user.vendor
    user.vendor = vendor

    return user


@pytest.fixture
def auth_client(api_client, vendor_user):
    api_client.force_authenticate(vendor_user)
    return api_client
