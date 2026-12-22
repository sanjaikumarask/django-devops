import pytest
from django.db import IntegrityError
from apps.reviews.models import Review


@pytest.mark.django_db
class TestReviewModel:

    def test_create_review_success(self, user, product, delivered_order):
        review = Review.objects.create(
            user=user,
            product=product,
            order=delivered_order,
            rating=4,
        )
        assert review.id is not None

    def test_string_representation(self, review):
        assert "user1" in str(review)
        assert "Test Product" in str(review)

    def test_rating_not_validated_at_db_level(
        self, user, product, delivered_order
    ):
        review = Review.objects.create(
            user=user,
            product=product,
            order=delivered_order,
            rating=10,
        )
        assert review.rating == 10

    def test_unique_review_per_product_per_order(
        self, user, product, delivered_order
    ):
        Review.objects.create(
            user=user,
            product=product,
            order=delivered_order,
            rating=5,
        )

        with pytest.raises(IntegrityError):
            Review.objects.create(
                user=user,
                product=product,
                order=delivered_order,
                rating=4,
            )

    def test_ordering_latest_first(self, review):
        latest = Review.objects.first()
        assert latest == review
