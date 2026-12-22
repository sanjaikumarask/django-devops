from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction

from apps.inventory.models import Inventory
from apps.vendor_panel.permissions import IsVendorUser


class VendorInventoryUpdateAPI(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]

    @transaction.atomic
    def patch(self, request, product_id):
        vendor = request.user.vendor

        inventory = Inventory.objects.select_for_update().filter(
            product_id=product_id,
            vendor=vendor,
        ).first()

        if not inventory:
            return Response(
                {"error": "Inventory not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        total_stock = request.data.get("total_stock")
        if total_stock is None:
            return Response(
                {"error": "total_stock required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        total_stock = int(total_stock)

        if total_stock < inventory.reserved_stock + inventory.sold_stock:
            return Response(
                {"error": "Stock less than reserved + sold"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        inventory.total_stock = total_stock
        inventory.save(update_fields=["total_stock"])

        return Response(
            {
                "total_stock": inventory.total_stock,
                "reserved_stock": inventory.reserved_stock,
                "sold_stock": inventory.sold_stock,
                "available_stock": inventory.available_stock,
            }
        )
