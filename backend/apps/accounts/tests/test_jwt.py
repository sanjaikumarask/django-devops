import pytest
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken
from django.contrib.auth import get_user_model

from apps.accounts.jwt import create_jwt_pair_for_user

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="jwtuser@example.com",
        username="jwtuser",
        password="strong-pass",
    )


@pytest.mark.django_db
class TestCreateJwtPairForUser:

    def test_returns_access_and_refresh_tokens(self, user):
        tokens = create_jwt_pair_for_user(user)

        assert "access" in tokens
        assert "refresh" in tokens

    def test_tokens_are_strings(self, user):
        tokens = create_jwt_pair_for_user(user)

        assert isinstance(tokens["access"], str)
        assert isinstance(tokens["refresh"], str)

    def test_tokens_are_valid_jwt(self, user):
        tokens = create_jwt_pair_for_user(user)

        access = AccessToken(tokens["access"])
        refresh = RefreshToken(tokens["refresh"])

        # JWT payloads are JSON → user_id is string
        assert int(access["user_id"]) == user.id
        assert int(refresh["user_id"]) == user.id

    def test_access_and_refresh_are_different(self, user):
        tokens = create_jwt_pair_for_user(user)

        assert tokens["access"] != tokens["refresh"]

    def test_function_has_no_side_effects(self, user):
        """
        Token creation must NOT modify user or DB state.
        """
        before = user.last_login

        create_jwt_pair_for_user(user)
        user.refresh_from_db()

        assert user.last_login == before
