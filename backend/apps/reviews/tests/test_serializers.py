import pytest
from rest_framework.test import APIRequestFactory
from apps.reviews.serializers import ReviewCreateSerializer


@pytest.mark.django_db
class TestReviewCreateSerializer:

    def _get_serializer(self, user, data):
        factory = APIRequestFactory()
        request = factory.post("/")
        request.user = user
        return ReviewCreateSerializer(
            data=data,
            context={"request": request},
        )

    def test_valid_review_creation(
        self, user, product, delivered_order, order_item
    ):
        serializer = self._get_serializer(
            user,
            {
                "product": product.id,
                "order_id": delivered_order.id,
                "rating": 5,
                "comment": "Nice",
            },
        )

        assert serializer.is_valid(), serializer.errors
        review = serializer.save()
        assert review.rating == 5

    def test_invalid_rating_rejected(
        self, user, product, delivered_order
    ):
        serializer = self._get_serializer(
            user,
            {
                "product": product.id,
                "order_id": delivered_order.id,
                "rating": 7,
            },
        )

        assert not serializer.is_valid()
        assert "rating" in serializer.errors

    def test_order_not_delivered(
        self, user, product, pending_order
    ):
        serializer = self._get_serializer(
            user,
            {
                "product": product.id,
                "order_id": pending_order.id,
                "rating": 5,
            },
        )

        assert not serializer.is_valid()
