# apps/cart/utils.py
import json
import redis
from decimal import Decimal

from django.conf import settings
from apps.products.models import Product


def get_redis_connection():
    return redis.from_url(settings.REDIS_URL, decode_responses=True)


class RedisCart:
    """
    Redis structure:
    cart:{user_id} -> {
        sku: JSON({
            sku,
            product_id,
            vendor_id,
            qty,
            price,
            name,
            image_url
        })
    }
    """

    def __init__(self, user_id):
        self.key = f"cart:{user_id}"
        self.r = get_redis_connection()

    # -------------------------------
    # INTERNAL
    # -------------------------------
    def _get_product(self, sku):
        return Product.objects.select_related("vendor").filter(sku=sku).first()

    def _build_item(self, *, sku, qty, vendor_id):
        product = self._get_product(sku)
        if not product:
            return None

        return {
            "sku": sku,
            "product_id": product.id,
            "vendor_id": vendor_id,
            "qty": int(qty),
            "price": str(product.price),  # store as string (Decimal safe)
            "name": product.name,
            "image_url": product.image.url if product.image else None,
        }

    # -------------------------------
    # CART OPS
    # -------------------------------
    def add(self, *, sku, qty, vendor_id):
        """
        Add or increment cart item.
        """
        raw = self.r.hget(self.key, sku)

        if raw:
            item = json.loads(raw)
            item["qty"] += int(qty)
        else:
            item = self._build_item(
                sku=sku,
                qty=qty,
                vendor_id=vendor_id,
            )

        if not item:
            return None

        self.r.hset(self.key, sku, json.dumps(item))
        return item

    def get(self, sku):
        raw = self.r.hget(self.key, sku)
        if not raw:
            return None
        return json.loads(raw)

    def update(self, sku, qty):
        """
        Set quantity. qty <= 0 removes item.
        """
        if qty <= 0:
            self.remove(sku)
            return None

        raw = self.r.hget(self.key, sku)
        if not raw:
            return None

        item = json.loads(raw)
        item["qty"] = int(qty)

        self.r.hset(self.key, sku, json.dumps(item))
        return item

    def list(self):
        raw_items = self.r.hgetall(self.key)
        items = {}

        for sku, raw in raw_items.items():
            item = json.loads(raw)
            item["price"] = Decimal(item["price"])  # restore Decimal
            items[sku] = item

        return items

    def remove(self, sku):
        self.r.hdel(self.key, sku)

    def clear(self):
        self.r.delete(self.key)
