import pytest
from django.urls import reverse, resolve

from apps.reviews.api import (
    CreateReviewView,
    MyReviewListView,
    ProductReviewListView,
    AdminPendingReviewListView,
    AdminApproveReviewView,
)


@pytest.mark.parametrize(
    "name, kwargs, view",
    [
        ("reviews:review-create", None, CreateReviewView),
        ("reviews:my-reviews", None, MyReviewListView),
        ("reviews:product-reviews", {"product_id": 1}, ProductReviewListView),
        ("reviews:admin-pending-reviews", None, AdminPendingReviewListView),
        ("reviews:admin-approve-review", {"pk": 1}, AdminApproveReviewView),
    ],
)
def test_review_urls(name, kwargs, view):
    url = reverse(name, kwargs=kwargs)
    assert resolve(url).func.view_class == view
