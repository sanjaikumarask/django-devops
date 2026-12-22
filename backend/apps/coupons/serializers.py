from rest_framework import serializers
from .models import Coupon

class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = [
            'id', 'code', 'discount_type', 'value', 
            'min_purchase_amount', 'max_discount_amount',
            'start_date', 'end_date', 'active'
        ]

class CouponValidationSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=50)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
