from django.db.models import Q
from rest_framework import viewsets, permissions, filters, pagination
from .models import Product
from .serializers import PublicProductSerializer

class StandardResultsSetPagination(pagination.PageNumberPagination):
    page_size = 12
    page_size_query_param = 'page_size'
    max_page_size = 100

class PublicProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Public storefront products
    - Only active & approved products
    - Includes aggregated inventory via serializer
    """

    serializer_class = PublicProductSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = StandardResultsSetPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "description", "sku"]

    def get_queryset(self):
        queryset = (
            Product.objects
            .filter(is_active=True, is_approved=True)
            .select_related("category", "vendor")
            .prefetch_related("inventories", "gallery")
            .order_by("-created_at")
        )
        
        category_name = self.request.query_params.get('category')
        if category_name:
            # Filter by category name or slug (case-insensitive)
            queryset = queryset.filter(
                Q(category__name__iexact=category_name) | Q(category__slug__iexact=category_name)
            )
            
        return queryset
