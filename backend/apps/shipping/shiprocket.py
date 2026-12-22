import logging
import re
import requests

from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)


class ShiprocketError(Exception):
    pass


class ShiprocketService:
    BASE_URL = settings.SHIPROCKET_BASE_URL.rstrip("/")
    TOKEN_CACHE_KEY = "shiprocket_auth_token"
    TOKEN_TTL = 60 * 60 * 8  # 8 hours

    # ==================================================
    # INTERNAL GUARDS
    # ==================================================
    def _ensure_enabled(self):
        if not settings.SHIPROCKET_ENABLED:
            raise ShiprocketError("Shiprocket shipping is disabled")

    def _normalize_phone(self, phone):
        phone = str(phone or "").strip()
        phone = phone.replace(" ", "").replace("-", "")

        if phone.startswith("+91"):
            phone = phone[3:]
        if phone.startswith("0"):
            phone = phone[1:]

        if not re.fullmatch(r"[6-9]\d{9}", phone):
            raise ShiprocketError(f"Invalid phone → {phone}")

        return phone

    # ==================================================
    # AUTH
    # ==================================================
    def _get_token(self):
        self._ensure_enabled()

        token = cache.get(self.TOKEN_CACHE_KEY)
        if token:
            return token

        res = requests.post(
            f"{self.BASE_URL}/auth/login",
            json={
                "email": settings.SHIPROCKET_EMAIL,
                "password": settings.SHIPROCKET_PASSWORD,
            },
            timeout=15,
        )

        if res.status_code != 200:
            raise ShiprocketError(f"Auth failed → {res.text}")

        token = res.json().get("token")
        if not token:
            raise ShiprocketError("Shiprocket token missing")

        cache.set(self.TOKEN_CACHE_KEY, token, self.TOKEN_TTL)
        return token

    def _headers(self):
        return {
            "Authorization": f"Bearer {self._get_token()}",
            "Content-Type": "application/json",
        }

    # ==================================================
    # CREATE SHIPMENT
    # ==================================================
    def create_shipment(self, shipment):
        self._ensure_enabled()

        if shipment.shiprocket_shipment_id:
            return {
                "shiprocket_order_id": shipment.shiprocket_order_id,
                "shiprocket_shipment_id": shipment.shiprocket_shipment_id,
            }

        vendor_order = shipment.vendor_order
        order = vendor_order.order
        vendor = vendor_order.vendor
        customer = order.customer_info or {}

        pickup_code = (
            vendor.pickup_location_code
            or getattr(settings, "SHIPROCKET_PICKUP_LOCATION", None)
        )
        if not pickup_code:
            raise ShiprocketError("Vendor pickup location missing")


        if order.payment_status != "PAID":
            raise ShiprocketError("COD not allowed")

        if not customer.get("address_line1"):
            raise ShiprocketError("Billing address missing")
        if not customer.get("city"):
            raise ShiprocketError("Billing city missing")
        if not customer.get("state"):
            raise ShiprocketError("Billing state missing")

        pincode = str(customer.get("pincode", "")).strip()
        if not re.fullmatch(r"\d{6}", pincode):
            raise ShiprocketError(f"Invalid pincode → {pincode}")

        phone = self._normalize_phone(customer.get("phone"))

        items = []
        subtotal = 0.0

        for item in vendor_order.items.all():
            price = float(item.price)
            qty = int(item.qty)
            subtotal += price * qty

            items.append({
                "name": item.product.name[:50],
                "sku": item.product.sku,
                "units": qty,
                "selling_price": price,
                "hsn": getattr(item.product, "hsn", "9999"),
            })

        if not items:
            raise ShiprocketError("No items in vendor order")

        payload = {
            "order_id": f"VO-{vendor_order.id}",
            "order_date": order.created_at.strftime("%Y-%m-%d %H:%M"),
            "pickup_location": pickup_code,

            "billing_customer_name": customer.get("first_name", "Guest"),
            "billing_last_name": customer.get("last_name", ""),
            "billing_address": customer["address_line1"],
            "billing_city": customer["city"],
            "billing_state": customer["state"],
            "billing_pincode": pincode,
            "billing_country": "India",
            "billing_email": customer.get("email", "guest@example.com"),
            "billing_phone": phone,

            "shipping_is_billing": True,
            "payment_method": "Prepaid",
            "sub_total": round(subtotal, 2),

            "length": 10,
            "breadth": 10,
            "height": 10,
            "weight": 0.5,

            "order_items": items,
        }

        if getattr(settings, "SHIPPING_MODE", "") == "MOCK":
            return {
                "shiprocket_order_id": f"MOCK-ORD-{vendor_order.id}",
                "shiprocket_shipment_id": f"MOCK-SHIP-{vendor_order.id}",
            }

        res = requests.post(
            f"{self.BASE_URL}/orders/create/adhoc",
            json=payload,
            headers=self._headers(),
            timeout=20,
        )

        if res.status_code == 401:
            cache.delete(self.TOKEN_CACHE_KEY)
            return self.create_shipment(shipment)

        if res.status_code != 200:
            raise ShiprocketError(f"Create failed → {res.text}")

        data = res.json()
        return {
            "shiprocket_order_id": str(data["order_id"]),
            "shiprocket_shipment_id": str(data["shipment_id"]),
        }

    # ==================================================
    # ASSIGN AWB (🔥 FIXED)
    # ==================================================
    def assign_awb(self, shipment):
        self._ensure_enabled()

        if not shipment.shiprocket_shipment_id:
            raise ShiprocketError("Shipment not created in Shiprocket")

        if getattr(settings, "SHIPPING_MODE", "") == "MOCK":
            return {
                "awb_code": f"MOCK-AWB-{shipment.id}",
                "courier_name": "Mock Courier",
                "provider_status": "AWB Assigned",
            }

        res = requests.post(
            f"{self.BASE_URL}/courier/assign/awb",
            json={"shipment_id": shipment.shiprocket_shipment_id},
            headers=self._headers(),
            timeout=20,
        )

        if res.status_code == 401:
            cache.delete(self.TOKEN_CACHE_KEY)
            return self.assign_awb(shipment)

        if res.status_code != 200:
            raise ShiprocketError(f"AWB HTTP error → {res.text}")

        data = res.json()

        # 🚨 THIS IS THE CRITICAL FIX
        if data.get("awb_assign_status") != 1:
            raise ShiprocketError(
                data.get("message", "AWB assignment failed")
            )

        return {
            "awb_code": data["awb_code"],
            "courier_name": data.get("courier_name"),
            "provider_status": data.get("status"),
        }
