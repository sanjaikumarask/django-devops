from rest_framework import viewsets, filters
from rest_framework.permissions import IsAdminUser
from apps.promotions.models import Promotion
from apps.coupons.models import Coupon
from apps.adminpanel_api.serializers import AdminPromotionSerializer, AdminCouponSerializer

class AdminPromotionViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    queryset = Promotion.objects.all().order_by('display_order')
    serializer_class = AdminPromotionSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'subtitle']
    ordering_fields = ['display_order', 'created_at']

class AdminCouponViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    queryset = Coupon.objects.all().order_by('-start_date')
    serializer_class = AdminCouponSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['code', 'discount_type']
    ordering_fields = ['start_date', 'end_date', 'value']
