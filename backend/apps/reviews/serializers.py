from rest_framework import serializers
from django.db import IntegrityError, transaction

from apps.orders.models import Order, OrderItem
from .models import Review


class ReviewCreateSerializer(serializers.ModelSerializer):
    order_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Review
        fields = ["id", "product", "order_id", "rating", "comment"]

    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

    def validate(self, attrs):
        request = self.context["request"]
        product = attrs["product"]
        order_id = attrs["order_id"]

        try:
            order = Order.objects.get(id=order_id, user=request.user)
        except Order.DoesNotExist:
            raise serializers.ValidationError("Invalid order.")

        if order.delivery_status != "DELIVERED":
            raise serializers.ValidationError(
                "You can review only delivered orders."
            )

        if not OrderItem.objects.filter(order=order, product=product).exists():
            raise serializers.ValidationError(
                "This product is not in this order."
            )

        attrs["order"] = order
        return attrs

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        validated_data.pop("order_id", None)

        try:
            # ✅ IMPORTANT: ensure DB rollback on unique constraint violation
            with transaction.atomic():
                return Review.objects.create(**validated_data)
        except IntegrityError:
            raise serializers.ValidationError(
                "You already reviewed this product for this order."
            )


class ReviewListSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()

    class Meta:
        model = Review
        fields = ["id", "user", "rating", "comment", "created_at"]


class AdminReviewSerializer(serializers.ModelSerializer):
    product = serializers.StringRelatedField()
    user = serializers.StringRelatedField()
    order = serializers.StringRelatedField()

    class Meta:
        model = Review
        fields = "__all__"


class ReviewApproveSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ["is_approved"]


# Default serializer expected by tests & generic usage
class ReviewSerializer(ReviewListSerializer):
    pass
