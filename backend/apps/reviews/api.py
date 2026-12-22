from django.db.models import Avg
from rest_framework import generics, permissions
from .models import Review
from .serializers import (
    ReviewCreateSerializer,
    ReviewListSerializer,
    AdminReviewSerializer,
    ReviewApproveSerializer,
)


# 📱 User creates review
class CreateReviewView(generics.CreateAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewCreateSerializer
    permission_classes = [permissions.IsAuthenticated]


# 🌍 Public product reviews (only approved)
class ProductReviewListView(generics.ListAPIView):
    serializer_class = ReviewListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Review.objects.filter(
            product_id=self.kwargs["product_id"],
            is_approved=True
        ).order_by("-created_at")


# 📱 My reviews (all mine)
class MyReviewListView(generics.ListAPIView):
    serializer_class = ReviewListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Review.objects.filter(
            user=self.request.user
        ).order_by("-created_at")


# 🧑‍💼 Admin pending reviews
class AdminPendingReviewListView(generics.ListAPIView):
    serializer_class = AdminReviewSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        return Review.objects.filter(
            is_approved=False
        ).order_by("-created_at")


# 🧑‍💼 Admin approve review
class AdminApproveReviewView(generics.UpdateAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewApproveSerializer
    permission_classes = [permissions.IsAdminUser]

    def perform_update(self, serializer):
        review = serializer.save()

        # Recalculate product stats only if approved
        if review.is_approved:
            product = review.product
            qs = Review.objects.filter(product=product, is_approved=True)

            product.rating = qs.aggregate(avg=Avg("rating"))["avg"] or 0
            product.reviews_count = qs.count()
            product.save(update_fields=["rating", "reviews_count"])
