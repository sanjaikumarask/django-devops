from rest_framework import serializers
from django.contrib.auth import get_user_model

from apps.orders.models import Order, OrderItem
from apps.orders.models.vendor_order import VendorOrder
from apps.products.models import Product
from apps.shipping.serializers import ShipmentSerializer
from apps.promotions.models import Promotion
from apps.coupons.models import Coupon
from apps.billing.models import Invoice
from apps.payments.models import Payment, Refund

User = get_user_model()


# ============================================================
# CUSTOMERS
# ============================================================
class AdminCustomerSerializer(serializers.ModelSerializer):
    total_orders = serializers.IntegerField(read_only=True)
    total_spent = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True, allow_null=True
    )
    last_order_at = serializers.DateTimeField(read_only=True, allow_null=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "date_joined",
            "total_orders",
            "total_spent",
            "last_order_at",
        ]


# ============================================================
# PRODUCTS (🔥 THIS IS THE KEY FIX)
# ============================================================
class AdminProductSerializer(serializers.ModelSerializer):
    vendor = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "sku",
            "vendor",
            "price",
            "is_active",
            "is_approved",
        ]

    def get_vendor(self, obj):
        return obj.vendor.name if obj.vendor else None


# ============================================================
# ORDERS – LIST
# ============================================================
class AdminOrderListSerializer(serializers.ModelSerializer):
    items_count = serializers.IntegerField(read_only=True)
    user_email = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "id",
            "total_amount",
            "order_status",
            "payment_status",
            "delivery_status",
            "created_at",
            "items_count",
            "user_email",
            "guest_id",
        ]

    def get_user_email(self, obj):
        return obj.user.email if obj.user else None


# ============================================================
# ORDER ITEMS
# ============================================================
class AdminOrderItemSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(source="product.sku", read_only=True)
    name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "sku", "name", "price", "qty"]
        read_only_fields = fields


# ============================================================
# VENDOR ORDERS
# ============================================================
class AdminVendorOrderSerializer(serializers.ModelSerializer):
    shipment = ShipmentSerializer(read_only=True)

    class Meta:
        model = VendorOrder
        fields = [
            "id",
            "vendor",
            "status",
            "subtotal",
            "commission",
            "vendor_earning",
            "is_paid",
            "created_at",
            "shipment",
        ]
        read_only_fields = fields


# ============================================================
# ORDERS – DETAIL
# ============================================================
class AdminOrderDetailSerializer(serializers.ModelSerializer):
    user_email = serializers.SerializerMethodField()
    items = AdminOrderItemSerializer(many=True, read_only=True)
    vendor_orders = AdminVendorOrderSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "total_amount",
            "order_status",
            "payment_status",
            "delivery_status",
            "guest_id",
            "created_at",
            "user_email",
            "items",
            "vendor_orders",
        ]

    def get_user_email(self, obj):
        return obj.user.email if obj.user else None

# ============================================================
# MARKETING
# ============================================================

class AdminPromotionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Promotion
        fields = '__all__'

class AdminCouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = '__all__'

# ============================================================
# FINANCIALS
# ============================================================

class AdminInvoiceSerializer(serializers.ModelSerializer):
    order_id = serializers.ReadOnlyField(source="order.id")
    pdf_file = serializers.SerializerMethodField()
    
    class Meta:
        model = Invoice
        fields = ["id", "order_id", "invoice_id", "amount", "pdf_file", "created_at"]

    def get_pdf_file(self, obj):
        if not obj.pdf_file: return None
        request = self.context.get("request")
        if request:
            return request.build_absolute_uri(f"/api/billing/invoices/{obj.id}/download/")
        return f"/api/billing/invoices/{obj.id}/download/"

class AdminPaymentSerializer(serializers.ModelSerializer):
    order_id = serializers.ReadOnlyField(source="order.id")
    customer_email = serializers.ReadOnlyField(source="order.user.email")

    class Meta:
        model = Payment
        fields = [
            "id", "order_id", "customer_email", "gateway", "amount", 
            "status", "gateway_payment_id", "created_at"
        ]

class AdminRefundSerializer(serializers.ModelSerializer):
    payment_id = serializers.ReadOnlyField(source="payment.id")

    class Meta:
        model = Refund
        fields = [
            "id", "payment_id", "amount", "reason", "status", 
            "gateway_refund_id", "created_at"
        ]
