from apps.accounts.serializers import MyTokenObtainPairSerializer


def create_jwt_pair_for_user(user):
    """
    Create access + refresh token for a user with custom role/vendor claims.
    Used by vendor login and custom auth flows.
    """
    refresh = MyTokenObtainPairSerializer.get_token(user)

    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }
