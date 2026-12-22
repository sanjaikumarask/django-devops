from django.urls import path
from .views import CouponViewSet

urlpatterns = [
    path('', CouponViewSet.as_view({'get': 'list'}), name='coupon-list'),
    path('validate/', CouponViewSet.as_view({'post': 'validate_coupon'}), name='coupon-validate'),
]
