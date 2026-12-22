from rest_framework import viewsets, permissions
from .models import Promotion
from .serializers import PromotionSerializer

class PromotionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Publicly viewable banners and trending promotions
    """
    queryset = Promotion.objects.filter(is_active=True)
    serializer_class = PromotionSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = super().get_queryset()
        banner_type = self.request.query_params.get('type')
        if banner_type:
            queryset = queryset.filter(banner_type=banner_type)
        return queryset
