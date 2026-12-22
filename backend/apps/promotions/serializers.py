from rest_framework import serializers
from .models import Promotion

class PromotionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Promotion
        fields = [
            'id', 'title', 'subtitle', 'image', 
            'banner_type', 'target_type', 'target_id', 
            'display_order'
        ]
