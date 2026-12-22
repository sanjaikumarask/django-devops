from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Wishlist
from .serializers import WishlistSerializer
from apps.products.models import Product

from apps.common.utils import OptionalJWTAuthentication

class WishlistViewSet(viewsets.ModelViewSet):
    authentication_classes = [OptionalJWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = WishlistSerializer

    def get_queryset(self):
        return Wishlist.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['post'], url_path='add')
    def add_to_wishlist(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['delete'], url_path='remove')
    def remove_from_wishlist(self, request):
        product_id = (
            request.data.get('product_id')
            or request.query_params.get('product_id')
        )
        if not product_id:
            return Response({"detail": "product_id is required"}, status=400)
        
        deleted_count, _ = Wishlist.objects.filter(
            user=request.user, 
            product_id=product_id
        ).delete()
        
        if deleted_count > 0:
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response({"detail": "Product not found in wishlist"}, status=404)
