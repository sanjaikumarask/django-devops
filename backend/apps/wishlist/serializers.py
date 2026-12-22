from rest_framework import serializers
from .models import Wishlist
from apps.products.serializers import PublicProductSerializer

class WishlistSerializer(serializers.ModelSerializer):
    product = PublicProductSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Wishlist
        fields = ['id', 'user', 'product', 'product_id', 'created_at']
        read_only_fields = ['id', 'user', 'created_at', 'product']

    def validate_product_id(self, value):
        from apps.products.models import Product
        if not Product.objects.filter(id=value).exists():
            raise serializers.ValidationError("Product does not exist")
        return value

    def create(self, validated_data):
        user = self.context['request'].user
        product_id = validated_data.pop('product_id')
        wishlist_item, created = Wishlist.objects.get_or_create(
            user=user, 
            product_id=product_id
        )
        return wishlist_item
