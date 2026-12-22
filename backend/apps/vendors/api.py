from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Vendor
from .serializers import VendorCreateSerializer, VendorDetailSerializer


class VendorSignupView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = VendorCreateSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        vendor = serializer.save()
        return Response(
            VendorDetailSerializer(vendor).data,
            status=201
        )


class VendorMeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not hasattr(request.user, "vendor"):
            return Response(
                {"detail": "Vendor not found"},
                status=404
            )

        vendor = request.user.vendor
        return Response(
            VendorDetailSerializer(vendor).data
        )
