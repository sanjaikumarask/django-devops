import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestReviewAPI:

    def test_create_review_requires_auth(self, client):
        url = reverse("reviews:review-create")
        response = client.post(url, {})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_user_can_create_review(
        self, client, user, product, delivered_order, order_item
    ):
        client.force_authenticate(user)

        url = reverse("reviews:review-create")
        response = client.post(
            url,
            {
                "product": product.id,
                "order_id": delivered_order.id,
                "rating": 5,
            },
        )

        assert response.status_code == status.HTTP_201_CREATED

    def test_public_reviews_only_show_approved(
        self, client, review
    ):
        review.is_approved = True
        review.save()

        url = reverse(
            "reviews:product-reviews",
            kwargs={"product_id": review.product.id},
        )

        response = client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_admin_can_approve_review(
        self, client, admin_user, review
    ):
        client.force_authenticate(admin_user)

        url = reverse(
            "reviews:admin-approve-review",
            kwargs={"pk": review.id},
        )

        response = client.patch(url, {"is_approved": True})
        assert response.status_code == status.HTTP_200_OK
