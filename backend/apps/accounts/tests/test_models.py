import pytest
from django.db import IntegrityError
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

from apps.accounts.models import SocialProfile

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="social@example.com",
        username="socialuser",
        password="pass1234",
    )


@pytest.mark.django_db
class TestSocialProfileModel:

    def test_create_social_profile_success(self, user):
        profile = SocialProfile.objects.create(
            user=user,
            provider="google",
            uid="google-123",
            extra_data={"name": "Test User"},
        )

        assert profile.id is not None
        assert profile.provider == "google"
        assert profile.uid == "google-123"
        assert profile.extra_data["name"] == "Test User"

    def test_one_to_one_user_constraint(self, user):
        SocialProfile.objects.create(
            user=user,
            provider="google",
            uid="google-123",
        )

        with pytest.raises(IntegrityError):
            SocialProfile.objects.create(
                user=user,
                provider="facebook",
                uid="fb-456",
            )

    def test_unique_provider_uid_constraint(self, user):
        SocialProfile.objects.create(
            user=user,
            provider="google",
            uid="duplicate-uid",
        )

        another_user = User.objects.create_user(
            email="another@example.com",
            username="another@example.com",
            password="password123",
        )

        with pytest.raises(IntegrityError):
            SocialProfile.objects.create(
                user=another_user,
                provider="google",
                uid="duplicate-uid",
            )

    def test_invalid_provider_fails_validation(self, user):
        profile = SocialProfile(
            user=user,
            provider="twitter",  # invalid choice
            uid="tw-123",
        )

        with pytest.raises(ValidationError):
            profile.full_clean()

    def test_extra_data_defaults_to_empty_dict(self, user):
        profile = SocialProfile.objects.create(
            user=user,
            provider="google",
            uid="google-xyz",
        )

        assert profile.extra_data == {}

    def test_string_representation(self, user):
        profile = SocialProfile.objects.create(
            user=user,
            provider="google",
            uid="google-abc",
        )

        assert str(profile) == f"{user.email} - google"
