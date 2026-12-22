from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django.http import HttpResponse, Http404
from .models import Invoice
from .serializers import InvoiceSerializer


class InvoiceViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Invoice.objects.select_related("order").order_by("-created_at")
        if user.is_staff or user.is_superuser:
            return qs
        return qs.filter(order__user=user)

    @action(detail=True, methods=["get"], permission_classes=[IsAuthenticated])
    def download(self, request, pk=None):
        invoice = self.get_object()
        if not invoice.pdf_file:
            raise Http404("PDF not found for this invoice")
        try:
            pdf_data = invoice.pdf_file.read()
        except Exception:
            raise Http404("Error fetching invoice PDF")
        response = HttpResponse(pdf_data, content_type="application/pdf")
        response["Content-Disposition"] = f'inline; filename="{invoice.invoice_id}.pdf"'
        return response
