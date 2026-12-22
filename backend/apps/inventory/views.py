from rest_framework import viewsets, permissions, filters, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db import transaction

from .models import Inventory, InventoryLog
from .serializers import InventorySerializer, InventoryLogSerializer


class InventoryViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.IsAdminUser]
    serializer_class = InventorySerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["product__sku", "product__name"]

    queryset = Inventory.objects.select_related(
        "product", "vendor"
    ).order_by("-id")

    @action(detail=True, methods=["patch"], url_path="adjust-stock")
    @transaction.atomic
    def adjust_stock(self, request, pk=None):
        inventory = Inventory.objects.select_for_update().get(pk=pk)

        try:
            new_total = int(request.data.get("total_stock"))
        except (TypeError, ValueError):
            return Response(
                {"error": "Valid total_stock required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if new_total < inventory.reserved_stock + inventory.sold_stock:
            return Response(
                {"error": "Invalid stock math"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        old = inventory.total_stock
        inventory.total_stock = new_total
        inventory.save(update_fields=["total_stock"])

        InventoryLog.objects.create(
            inventory=inventory,
            change=new_total - old,
            reason="Admin stock update",
            reference_type="admin",
            updated_by=request.user,
        )

        return Response(self.get_serializer(inventory).data)


class InventoryLogViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.IsAdminUser]
    serializer_class = InventoryLogSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["inventory__product__sku", "inventory__product__name"]

    queryset = InventoryLog.objects.select_related(
        "inventory", "inventory__product", "inventory__vendor"
    ).order_by("-created_at")
