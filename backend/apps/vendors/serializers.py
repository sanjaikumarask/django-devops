from rest_framework import serializers
from .models import Vendor


class VendorCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = [
            "name",
            "description",
            "email",
            "phone",
            "gst_number",
            "pan_number",
        ]

    def create(self, validated_data):
        user = self.context["request"].user

        # HARD RULE: one vendor per user
        if hasattr(user, "vendor"):
            raise serializers.ValidationError("Vendor already exists")

        return Vendor.objects.create(
            owner=user,
            **validated_data
        )


class VendorDetailSerializer(serializers.ModelSerializer):
    owner_email = serializers.EmailField(source="owner.email", read_only=True)

    class Meta:
        model = Vendor
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "email",
            "phone",
            "is_active",
            "is_approved",
            "gst_number",
            "pan_number",
            "created_at",
            "owner_email",
        ]
        read_only_fields = (
            "id",
            "slug",
            "is_active",
            "is_approved",
            "created_at",
        )
