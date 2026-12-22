import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.vendors.models import Vendor


@pytest.fixture
def user():
    User = get_user_model()
    return User.objects.create_user(
        username="user",
        password="pass1234",
        email="user@test.com",
    )


@pytest.fixture
def auth_client(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def vendor_user(user):
    vendor = Vendor.objects.create(
        owner=user,
        name="Test Vendor",
        email="vendor@test.com",
        phone="9999999999",
        is_active=True,
        is_approved=True,
        is_verified=True,
    )
    user.vendor = vendor
    return user
