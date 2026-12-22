from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import UserProfile

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ["phone", "avatar"]


class UserSerializer(serializers.ModelSerializer):
    is_vendor = serializers.SerializerMethodField()
    vendor = serializers.SerializerMethodField()
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_vendor",
            "vendor",
            "profile",
        ]

    def get_is_vendor(self, obj):
        return hasattr(obj, "vendor")

    def get_vendor(self, obj):
        if not hasattr(obj, "vendor"):
            return None

        v = obj.vendor
        return {
            "id": v.id,
            "name": v.name,
            "slug": v.slug,
            "is_active": v.is_active,
            "is_approved": v.is_approved,
            "is_verified": v.is_verified,
        }


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source="user.first_name", required=False)
    last_name = serializers.CharField(source="user.last_name", required=False)

    class Meta:
        model = UserProfile
        fields = ["first_name", "last_name", "phone", "avatar"]

    def update(self, instance, validated_data):
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"UPDATING PROFILE. Validated Data: {validated_data}")

        user_data = validated_data.pop("user", {})
        user = instance.user

        if user_data:
            if "first_name" in user_data:
                user.first_name = user_data["first_name"]
            if "last_name" in user_data:
                user.last_name = user_data["last_name"]
            user.save()
            logger.info(f"Updated user {user.username}: first_name={user.first_name}, last_name={user.last_name}")

        return super().update(instance, validated_data)


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "first_name", "last_name"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user




class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields[self.username_field].required = False
        self.fields["email"] = serializers.EmailField(required=False)

    def validate(self, attrs):
        # Allow either 'email' or 'username' in the request
        user_identifier = (attrs.get("username") or attrs.get("email") or "").strip()
        if not user_identifier:
            raise serializers.ValidationError({"email": "Email or Username is required"})

        if "@" in user_identifier:
            candidate = User.objects.filter(email__iexact=user_identifier).first()
            if candidate:
                user_identifier = candidate.get_username()

        attrs["username"] = user_identifier
        data = super().validate(attrs)
        
        # Add user data to the response
        user_serializer = UserSerializer(self.user)
        data["user"] = user_serializer.data
        return data

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token["user_id"] = user.id
        token["email"] = user.email
        token["username"] = user.get_username()

        if user.is_superuser or user.is_staff:
            token["role"] = "admin"

        elif hasattr(user, "vendor"):
            v = user.vendor
            token["role"] = "vendor"
            token["vendor_id"] = v.id
            token["vendor_slug"] = v.slug
            token["vendor_active"] = v.is_active
            token["vendor_approved"] = v.is_approved

        else:
            token["role"] = "customer"

        return token


class LoginResponseSerializer(serializers.Serializer):
    """
    OUTPUT serializer only
    """
    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserSerializer(read_only=True)
