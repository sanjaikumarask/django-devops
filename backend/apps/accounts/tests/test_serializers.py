import pytest
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model

from apps.accounts.serializers import (
    UserSerializer,
    MyTokenObtainPairSerializer,
    LoginResponseSerializer,
)

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="user@example.com",
        username="testuser",
        password="strong-pass",
    )


@pytest.mark.django_db
class TestUserSerializer:

    def test_user_serializer_with_vendor(self, user):
        from apps.vendors.models import Vendor

        vendor = Vendor.objects.create(
            owner=user,                 # ✅ FIX
            name="Test Vendor",
            email="vendor@test.com",
            phone="9999999999",
            is_active=True,
            is_approved=False,
            is_verified=False,
        )

        data = UserSerializer(user).data

        assert data["is_vendor"] is True
        assert data["vendor"]["id"] == vendor.id
        assert data["vendor"]["slug"] == vendor.slug
        assert data["vendor"]["is_active"] is True


@pytest.mark.django_db
class TestMyTokenObtainPairSerializer:

    def test_customer_role_token(self, user):
        token = MyTokenObtainPairSerializer.get_token(user)

        assert token["role"] == "customer"
        assert token["user_id"] == user.id
        assert token["email"] == user.email

    def test_admin_role_token(self, db):
        admin = User.objects.create_superuser(
            email="admin@example.com",
            username="admin",
            password="adminpass",
        )

        token = MyTokenObtainPairSerializer.get_token(admin)
        assert token["role"] == "admin"

    def test_vendor_role_token(self, user):
        from apps.vendors.models import Vendor

        vendor = Vendor.objects.create(
            owner=user,                 # ✅ FIX
            name="Vendor Inc",
            email="vendor@inc.com",
            phone="9999999999",
            is_active=True,
            is_approved=True,
            is_verified=True,
        )

        token = MyTokenObtainPairSerializer.get_token(user)

        assert token["role"] == "vendor"
        assert token["vendor_id"] == vendor.id
        assert token["vendor_slug"] == vendor.slug
        assert token["vendor_active"] is True
        assert token["vendor_approved"] is True


@pytest.mark.django_db
class TestLoginResponseSerializer:

    def test_login_response_shape(self, user):
        refresh = RefreshToken.for_user(user)

        payload = {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": UserSerializer(user).data,
        }

        serializer = LoginResponseSerializer(payload)
        assert serializer.data["user"]["username"] == user.username
