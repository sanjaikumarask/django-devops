from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.contrib.auth import authenticate, get_user_model

from apps.accounts.jwt import create_jwt_pair_for_user
from apps.vendors.models import Vendor

User = get_user_model()


class VendorLoginAPI(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = (request.data.get("email") or "").strip()
        password = request.data.get("password")

        if not email or not password:
            return Response({"detail": "Email and password required"}, status=400)

        candidate = User.objects.filter(email__iexact=email).first()
        username = candidate.username if candidate else email
        user = authenticate(username=username, password=password)
        if not user:
            return Response({"detail": "Invalid credentials"}, status=401)

        # Must be a vendor
        if not hasattr(user, "vendor"):
            return Response({"detail": "Not a vendor account"}, status=403)

        vendor = user.vendor
        if not vendor.is_active or not vendor.is_approved:
            return Response({"detail": "Vendor not approved"}, status=403)

        tokens = create_jwt_pair_for_user(user)

        return Response({
            "access": tokens["access"],
            "refresh": tokens["refresh"],
            "user": {
                "id": user.id,
                "email": user.email,
                "role": "vendor",
            }
        })
