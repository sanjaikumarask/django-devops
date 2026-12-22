import pytest
from django.contrib.auth import get_user_model
from allauth.socialaccount.models import SocialAccount
from allauth.socialaccount.signals import social_account_added

from apps.accounts.models import SocialProfile

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="socialuser",
        email="social@example.com",
        password="pass1234",
    )


@pytest.fixture
def social_account(user):
    return SocialAccount.objects.create(
        user=user,
        provider="google",
        uid="google-uid-123",
        extra_data={"email": "social@example.com"},
    )


@pytest.mark.django_db
class TestCreateSocialProfileSignal:

    def _send_signal(self, account):
        """
        Helper to simulate django-allauth SocialLogin object.
        """
        social_account_added.send(
            sender=SocialAccount,
            request=None,
            sociallogin=type(
                "SocialLogin",
                (),
                {"account": account},
            )(),
        )

    def test_social_profile_created_on_signal(self, user, social_account):
        self._send_signal(social_account)

        profile = SocialProfile.objects.get(user=user)

        assert profile.provider == "google"
        assert profile.uid == "google-uid-123"
        assert profile.extra_data["email"] == "social@example.com"

    def test_signal_is_idempotent(self, user, social_account):
        # Fire signal twice (realistic scenario)
        self._send_signal(social_account)
        self._send_signal(social_account)

        profiles = SocialProfile.objects.filter(user=user)
        assert profiles.count() == 1

    def test_extra_data_defaults_to_empty_dict(self, user):
        account = SocialAccount.objects.create(
            user=user,
            provider="facebook",
            uid="fb-uid-999",
            extra_data={},  # ✅ MUST be dict, never None
        )

        self._send_signal(account)

        profile = SocialProfile.objects.get(user=user)
        assert profile.extra_data == {}
