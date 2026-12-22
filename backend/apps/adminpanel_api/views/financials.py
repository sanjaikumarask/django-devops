from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from apps.billing.models import Invoice
from apps.payments.models import Payment, Refund

from apps.adminpanel_api.serializers import (
    AdminInvoiceSerializer,
    AdminPaymentSerializer,
    AdminRefundSerializer,
)

class AdminInvoiceViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = AdminInvoiceSerializer
    queryset = Invoice.objects.all().order_by("-created_at")

class AdminPaymentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = AdminPaymentSerializer
    queryset = Payment.objects.select_related("order__user").order_by("-created_at")

class AdminRefundViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = AdminRefundSerializer
    queryset = Refund.objects.order_by("-created_at")

    @action(detail=True, methods=["post"])
    def mark_success(self, request, pk=None):
        refund = self.get_object()
        if refund.status != Refund.STATUS_PENDING:
            return Response({"error": "Can only mark pending refunds as success."}, status=status.HTTP_400_BAD_REQUEST)
        
        refund.status = Refund.STATUS_SUCCESS
        refund.save(update_fields=["status"])
        
        return Response({"status": "Refund marked as SUCCESS"})

    @action(detail=True, methods=["post"])
    def mark_failed(self, request, pk=None):
        refund = self.get_object()
        if refund.status != Refund.STATUS_PENDING:
            return Response({"error": "Can only mark pending refunds as failed."}, status=status.HTTP_400_BAD_REQUEST)

        refund.status = Refund.STATUS_FAILED
        refund.save(update_fields=["status"])

        return Response({"status": "Refund marked as FAILED"})
