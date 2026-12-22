import hmac
import json
import logging

from django.conf import settings
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.dateparse import parse_datetime
from django.utils.timezone import now, is_naive, make_aware

from apps.shipping.models import Shipment, ShipmentEvent
from apps.orders.services.order_status import recompute_order_delivery_status
from apps.payments.services.rto_service import handle_vendor_order_rto

logger = logging.getLogger(__name__)


# Shiprocket → internal shipment terminal states
SHIPROCKET_STATUS_MAP = {
    "DELIVERED": "DELIVERED",
    "RTO INITIATED": "RTO",
    "RTO DELIVERED": "RTO",
    "CANCELLED": "CANCELLED",
    "FAILED": "FAILED",
}


@csrf_exempt
def shiprocket_webhook(request):
    """
    Shiprocket webhook handler (PRODUCTION).

    RULES:
    - Shipment is source of truth
    - Idempotent
    - Terminal transitions only
    - VendorOrder NEVER uses RTO state
    """

    if request.method != "POST":
        return JsonResponse({"ok": True})

    if not settings.SHIPROCKET_ENABLED:
        return JsonResponse({"ok": True})

    # -------------------------------------------------
    # AUTH (STRICT)
    # -------------------------------------------------
    secret = getattr(settings, "SHIPROCKET_WEBHOOK_SECRET", "") or ""
    token = request.headers.get("X-Shiprocket-Token") or ""
    if not secret or not hmac.compare_digest(token, secret):
        logger.warning("Invalid Shiprocket webhook token")
        return JsonResponse({"ok": True})

    # -------------------------------------------------
    # PARSE PAYLOAD
    # -------------------------------------------------
    try:
        payload = json.loads(request.body.decode())
    except Exception:
        logger.exception("Invalid Shiprocket webhook payload")
        return JsonResponse({"ok": True})

    sr_status_raw = (payload.get("current_status") or "").upper()
    new_status = SHIPROCKET_STATUS_MAP.get(sr_status_raw)

    if not new_status:
        return JsonResponse({"ok": True})

    sr_shipment_id = payload.get("shipment_id")
    awb = payload.get("awb")

    if not sr_shipment_id and not awb:
        return JsonResponse({"ok": True})

    try:
        with transaction.atomic():
            qs = (
                Shipment.objects
                .select_for_update()
                .select_related("vendor_order", "vendor_order__order")
            )

            shipment = (
                qs.filter(shiprocket_shipment_id=str(sr_shipment_id)).first()
                if sr_shipment_id
                else qs.filter(awb_code=awb).first()
            )
            if not shipment:
                logger.warning("Shipment not found for Shiprocket webhook")
                return JsonResponse({"ok": True})

            vendor_order = shipment.vendor_order
            order = vendor_order.order

            # -------------------------------------------------
            # TERMINAL GUARD (BEFORE EVENT)
            # -------------------------------------------------
            if shipment.status in Shipment.TERMINAL_STATES:
                return JsonResponse({"ok": True})

            # -------------------------------------------------
            # EVENT (IDEMPOTENT)
            # -------------------------------------------------
            raw_time = payload.get("current_timestamp") or payload.get("event_time")
            event_time = parse_datetime(raw_time) if raw_time else now()
            if event_time and is_naive(event_time):
                event_time = make_aware(event_time)
            if not event_time or event_time > now():
                event_time = now()

            ShipmentEvent.objects.get_or_create(
                shipment=shipment,
                event_code=sr_status_raw,
                event_time=event_time,
                defaults={
                    "event_message": payload.get("status_description", ""),
                    "raw_payload": payload,
                },
            )

            # -------------------------------------------------
            # STATE VALIDATION
            # -------------------------------------------------
            if shipment.status != "SHIPPED":
                logger.warning(
                    "Rejected webhook transition %s → %s (shipment=%s)",
                    shipment.status,
                    new_status,
                    shipment.id,
                )
                return JsonResponse({"ok": True})

            # -------------------------------------------------
            # UPDATE SHIPMENT
            # -------------------------------------------------
            shipment.status = new_status
            shipment.provider_status = sr_status_raw
            shipment.tracking_url = payload.get(
                "tracking_url",
                shipment.tracking_url,
            )
            shipment.save(
                update_fields=["status", "provider_status", "tracking_url"]
            )

            # -------------------------------------------------
            # BUSINESS STATE SYNC
            # -------------------------------------------------
            if new_status == "DELIVERED":
                if vendor_order.status != "DELIVERED":
                    vendor_order.status = "DELIVERED"
                    vendor_order.save(update_fields=["status"])
                    recompute_order_delivery_status(order)

            elif new_status == "RTO":
                handle_vendor_order_rto(
                    vendor_order_id=vendor_order.id,
                    source="shiprocket",
                )
                recompute_order_delivery_status(order)

            elif new_status in {"CANCELLED", "FAILED"}:
                if vendor_order.status not in {"DELIVERED"}:
                    vendor_order.status = "CANCELLED"
                    vendor_order.save(update_fields=["status"])
                    recompute_order_delivery_status(order)

            # 🔔 Notify User of status change
            try:
                from apps.notifications.utils import send_notification_event
                send_notification_event("order.status_update", {
                    "order_id": order.id,
                    "user_id": order.user_id,
                    "status": new_status,
                })
            except Exception:
                pass

    except Shipment.DoesNotExist:
        logger.warning("Shipment not found for Shiprocket webhook")

    return JsonResponse({"ok": True})
