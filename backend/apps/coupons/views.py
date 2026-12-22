from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Coupon
from .serializers import CouponSerializer, CouponValidationSerializer

from apps.common.utils import OptionalJWTAuthentication

class CouponViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Publicly viewable coupons (promotional)
    """
    queryset = Coupon.objects.filter(active=True)
    serializer_class = CouponSerializer
    authentication_classes = [OptionalJWTAuthentication]
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'], url_path='validate', permission_classes=[permissions.IsAuthenticated])
    def validate_coupon(self, request):
        serializer = CouponValidationSerializer(data=request.data)
        if serializer.is_valid():
            code = serializer.validated_data['code']
            total_amount = serializer.validated_data['total_amount']
            
            try:
                coupon = Coupon.objects.get(code__iexact=code)
                is_valid, message = coupon.is_valid(request.user, total_amount)
                
                if is_valid:
                    discount = coupon.calculate_discount(total_amount)
                    return Response({
                        "valid": True,
                        "code": coupon.code,
                        "discount_amount": str(discount),
                        "discount_type": coupon.discount_type,
                        "discount_value": str(coupon.value),
                        "message": message
                    })
                else:
                    return Response({
                        "valid": False,
                        "message": message
                    }, status=status.HTTP_400_BAD_REQUEST)
                    
            except Coupon.DoesNotExist:
                return Response({
                    "valid": False,
                    "message": "Invalid coupon code"
                }, status=status.HTTP_404_NOT_FOUND)
                
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
