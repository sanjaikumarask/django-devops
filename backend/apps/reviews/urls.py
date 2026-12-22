from django.urls import path
from .api import (
    CreateReviewView,
    ProductReviewListView,
    MyReviewListView,
    AdminPendingReviewListView,
    AdminApproveReviewView,
)

app_name = "reviews"

urlpatterns = [
    path("", CreateReviewView.as_view(), name="review-create"),
    path("my/", MyReviewListView.as_view(), name="my-reviews"),
    path("products/<int:product_id>/reviews/", ProductReviewListView.as_view(), name="product-reviews"),
    path("admin/reviews/pending/", AdminPendingReviewListView.as_view(), name="admin-pending-reviews"),
    path("admin/reviews/<int:pk>/approve/", AdminApproveReviewView.as_view(), name="admin-approve-review"),
]
