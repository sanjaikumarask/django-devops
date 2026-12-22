from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import F
from django.utils.timezone import now

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status

from apps.products.models import Product
from apps.inventory.models import Inventory, InventoryReservation
from apps.inventory.services.reservation import reserve_stock, release_reservation
from apps.common.utils import get_uid
from .utils import RedisCart


def _resolve_sku(request):
    sku = request.data.get("sku")
    if sku:
        return sku
    product_id = request.data.get("product_id")
    if product_id:
        product = Product.objects.filter(id=product_id).only("sku").first()
        return product.sku if product else None
    return None


def _release_cart_reservation(uid, product_sku=None):
    qs = InventoryReservation.objects.select_for_update().select_related("inventory").filter(
        order_id=f"CART:{uid}",
        status=InventoryReservation.STATUS_RESERVED,
    )
    if product_sku:
        qs = qs.filter(inventory__product__sku=product_sku)
    for res in qs:
        release_reservation(res)


class BaseCartAPIView(APIView):
    permission_classes = [AllowAny]


# ============================================================
# ADD TO CART
# ============================================================
class CartAddView(BaseCartAPIView):
    @transaction.atomic
    def post(self, request):
        uid = get_uid(request)
        if not uid:
            return Response(
                {"detail": "guest_id required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        product_id = request.data.get("product_id")
        if not product_id:
            return Response(
                {"detail": "product_id required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            qty = int(request.data.get("qty", 1))
            if qty < 1:
                raise ValueError
        except (TypeError, ValueError):
            return Response(
                {"detail": "qty must be positive integer"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        product = Product.objects.filter(
            id=product_id,
            is_active=True,
            is_approved=True,
        ).first()

        if not product:
            return Response(
                {"detail": "Product not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        cart = RedisCart(uid)
        existing_cart_item = cart.get(product.sku)
        existing_qty = int(existing_cart_item["qty"]) if existing_cart_item else 0
        target_qty = existing_qty + qty

        if existing_cart_item:
            inventory = (
                Inventory.objects
                .select_for_update()
                .filter(product=product, vendor_id=existing_cart_item["vendor_id"])
                .first()
            )
        else:
            inventory = (
                Inventory.objects
                .select_for_update()
                .filter(
                    product=product,
                    total_stock__gt=F("reserved_stock") + F("sold_stock"),
                )
                .order_by("-total_stock")
                .first()
            )

        if not inventory or inventory.available_stock < qty:
            return Response(
                {"detail": "Not enough stock available"},
                status=status.HTTP_409_CONFLICT,
            )

        reserve_stock(
            product=product,
            vendor=inventory.vendor,
            quantity=target_qty,
            order_id=f"CART:{uid}",
            expires_at=now() + timedelta(minutes=15),
        )

        item = cart.add(
            sku=product.sku,
            qty=qty,
            vendor_id=inventory.vendor_id,
        )

        return Response(item, status=status.HTTP_200_OK)


# ============================================================
# UPDATE CART ITEM (supports sku OR product_id)
# ============================================================
class CartUpdateView(BaseCartAPIView):
    @transaction.atomic
    def post(self, request):
        uid = get_uid(request)
        if not uid:
            return Response(
                {"detail": "guest_id required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        sku = _resolve_sku(request)
        if not sku:
            return Response(
                {"detail": "sku or product_id required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            qty = int(request.data.get("qty"))
            if qty < 0:
                raise ValueError
        except (TypeError, ValueError):
            return Response(
                {"detail": "qty must be >= 0"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart = RedisCart(uid)
        item = cart.get(sku)

        if not item:
            return Response(
                {"detail": "Item not in cart"},
                status=status.HTTP_404_NOT_FOUND,
            )

        if qty == 0:
            _release_cart_reservation(uid, product_sku=sku)
            cart.remove(sku)
            return Response({"ok": True}, status=200)

        inventory = (
            Inventory.objects
            .select_for_update()
            .select_related("product", "vendor")
            .filter(
                product__sku=sku,
                vendor_id=item["vendor_id"],
            )
            .first()
        )

        existing_res = InventoryReservation.objects.filter(
            inventory=inventory,
            order_id=f"CART:{uid}",
            status=InventoryReservation.STATUS_RESERVED,
        ).first() if inventory else None
        reserved_by_user = existing_res.quantity if existing_res else 0

        if not inventory or (inventory.available_stock + reserved_by_user) < qty:
            return Response(
                {"detail": "Not enough stock available"},
                status=status.HTTP_409_CONFLICT,
            )

        reserve_stock(
            product=inventory.product,
            vendor=inventory.vendor,
            quantity=qty,
            order_id=f"CART:{uid}",
            expires_at=now() + timedelta(minutes=15),
        )

        updated = cart.update(sku, qty)
        return Response(updated, status=200)


# ============================================================
# LIST CART
# ============================================================
class CartListView(BaseCartAPIView):
    def get(self, request):
        uid = get_uid(request)
        if not uid:
            return Response(
                {"detail": "guest_id required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart = RedisCart(uid).list()
        items = []
        total = Decimal("0.00")

        if not cart:
            return Response(
                {"items": [], "total_amount": "0.00"},
                status=status.HTTP_200_OK,
            )

        skus = [item["sku"] for item in cart.values()]
        products = {
            p.sku: p
            for p in Product.objects.filter(sku__in=skus)
        }

        for item in cart.values():
            product = products.get(item["sku"])
            if not product:
                continue

            line_total = product.price * item["qty"]
            total += line_total

            items.append({
                "sku": item["sku"],
                "qty": item["qty"],
                "vendor_id": item["vendor_id"],
                "line_total": str(line_total),
                "product": {
                    "id": product.id,
                    "sku": product.sku,
                    "name": product.name,
                    "price": str(product.price),
                    "image_url": (
                        request.build_absolute_uri(product.image.url)
                        if product.image else None
                    ),
                },
            })

        return Response(
            {
                "items": items,
                "total_amount": str(total),
            },
            status=status.HTTP_200_OK,
        )


# ============================================================
# REMOVE ITEM (supports sku OR product_id)
# ============================================================
class CartRemoveView(BaseCartAPIView):
    @transaction.atomic
    def post(self, request):
        uid = get_uid(request)
        if not uid:
            return Response(
                {"detail": "guest_id required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        sku = _resolve_sku(request)
        if not sku:
            return Response(
                {"detail": "sku or product_id required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        _release_cart_reservation(uid, product_sku=sku)
        RedisCart(uid).remove(sku)
        return Response({"ok": True}, status=200)


# ============================================================
# CLEAR CART
# ============================================================
class CartClearView(BaseCartAPIView):
    @transaction.atomic
    def post(self, request):
        uid = get_uid(request)
        if not uid:
            return Response(
                {"detail": "guest_id required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        _release_cart_reservation(uid)
        RedisCart(uid).clear()
        return Response({"ok": True}, status=200)
