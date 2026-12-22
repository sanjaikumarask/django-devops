from decimal import Decimal
import re

from django.db import transaction
from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.products.models import Product
from apps.cart.utils import RedisCart
from apps.shipping.serializers import ShipmentSerializer
from apps.orders.models import Order, OrderItem
from apps.orders.models.vendor_order import VendorOrder
from apps.common.utils import get_uid
from apps.orders.services.checkout import checkout_create_order

User = get_user_model()


# =====================================================
# ORDER ITEM (READ ONLY)
# =====================================================
class OrderItemReadSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="product.name",
        read_only=True,
    )

    class Meta:
        model = OrderItem
        fields = (
            "id",
            "product_name",
            "sku",
            "price",
            "qty",
            "status",
        )
        read_only_fields = fields


# =====================================================
# ORDER LIST (ADMIN + GUEST)
# =====================================================
class OrderListSerializer(serializers.ModelSerializer):
    items_count = serializers.IntegerField(read_only=True)
    user_email = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = (
            "id",
            "total_amount",
            "order_status",
            "payment_status",
            "delivery_status",
            "created_at",
            "items_count",
            "user_email",
            "guest_id",
        )

    def get_user_email(self, obj):
        return obj.user.email if obj.user else None


# =====================================================
# ORDER CREATE (GUEST CHECKOUT)
# =====================================================
class OrderCreateSerializer(serializers.Serializer):
    guest_id = serializers.CharField(required=False, allow_blank=True)
    customer_info = serializers.DictField(required=True)

    REQUIRED_FIELDS = {
        "first_name",
        "phone",
        "address_line1",
        "city",
        "state",
        "pincode",
    }

    def validate_customer_info(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("customer_info must be an object")

        missing = self.REQUIRED_FIELDS - value.keys()
        if missing:
            raise serializers.ValidationError(
                f"Missing customer fields: {', '.join(sorted(missing))}"
            )

        phone = str(value.get("phone", "")).strip().replace(" ", "").replace("-", "")
        if phone.startswith("+91"):
            phone = phone[3:]
        if phone.startswith("0"):
            phone = phone[1:]

        if not re.fullmatch(r"[6-9]\d{9}", phone):
            raise serializers.ValidationError("Invalid phone number")

        pincode = str(value.get("pincode", "")).strip()
        if not re.fullmatch(r"\d{6}", pincode):
            raise serializers.ValidationError("Invalid pincode")

        value["phone"] = phone
        value["pincode"] = pincode
        return value

    def validate(self, attrs):
        request = self.context.get("request")
        uid = get_uid(request)

        if not uid:
            raise serializers.ValidationError("guest_id is required for unauthenticated users")

        cart = RedisCart(uid)
        if not cart.list():
            raise serializers.ValidationError("Cart is empty")
        
        attrs["_uid"] = uid
        attrs["_user"] = request.user if request and request.user.is_authenticated else None
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        uid = validated_data["_uid"]
        user = validated_data["_user"]
        customer_info = validated_data["customer_info"]

        cart = RedisCart(uid)
        cart_items = cart.list()

        normalized_items = []

        for item in cart_items.values():
            try:
                product_id = int(item["product_id"])
                vendor_id = int(item["vendor_id"])
                qty = int(item["qty"])
            except Exception:
                raise serializers.ValidationError("Invalid cart item")

            if qty <= 0:
                continue

            sku = item.get("sku")
            product = (
                Product.objects.select_related("vendor").filter(id=product_id, is_active=True, is_approved=True).first()
                if product_id
                else Product.objects.select_related("vendor").filter(sku=sku, is_active=True, is_approved=True).first()
            )
            if not product:
                raise serializers.ValidationError("Product is no longer available")

            from apps.vendors.models import Vendor
            vendor = Vendor.objects.filter(id=vendor_id).first() or product.vendor

            normalized_items.append({
                "product": product,
                "vendor": vendor,
                "qty": qty,
                "price": Decimal(product.price),
            })

        order = checkout_create_order(
            user=user,
            guest_id=None if user else uid,
            cart_items=normalized_items,
            address=customer_info,
        )

        from django.db import transaction
        transaction.on_commit(cart.clear)
        return order


# =====================================================
# ADMIN: VENDOR ORDER + SHIPMENT
# =====================================================
class AdminVendorOrderSerializer(serializers.ModelSerializer):
    shipment = ShipmentSerializer(read_only=True)

    class Meta:
        model = VendorOrder
        fields = (
            "id",
            "vendor",
            "status",
            "subtotal",
            "commission",
            "vendor_earning",
            "is_paid",
            "created_at",
            "shipment",
        )


# =====================================================
# ADMIN: ORDER DETAIL
# =====================================================
class AdminOrderDetailSerializer(serializers.ModelSerializer):
    user_email = serializers.SerializerMethodField()
    items = OrderItemReadSerializer(many=True, read_only=True)
    vendor_orders = AdminVendorOrderSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            "id",
            "total_amount",
            "order_status",
            "payment_status",
            "delivery_status",
            "customer_info",
            "guest_id",
            "created_at",
            "user_email",
            "items",
            "vendor_orders",
        )

    def get_user_email(self, obj):
        return obj.user.email if obj.user else None


# =====================================================
# BACKWARD COMPATIBILITY
# =====================================================
OrderDetailSerializer = AdminOrderDetailSerializer


# =====================================================
# USER ORDER DETAIL
# =====================================================
class UserOrderSerializer(serializers.ModelSerializer):
    items = OrderItemReadSerializer(many=True, read_only=True)
    invoice_url = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = (
            "id",
            "total_amount",
            "order_status",
            "payment_status",
            "delivery_status",
            "created_at",
            "items",
            "customer_info",
            "invoice_url",
        )

    def get_invoice_url(self, obj):
        try:
            if hasattr(obj, "invoice") and obj.invoice.pdf_file:
                request = self.context.get("request")
                if request:
                    return request.build_absolute_uri(f"/api/billing/invoices/{obj.invoice.id}/download/")
                return f"/api/billing/invoices/{obj.invoice.id}/download/"
        except Exception:
            pass
        return None



# =====================================================
# CUSTOMER DETAIL
# =====================================================
class CustomerDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "date_joined",
        )
