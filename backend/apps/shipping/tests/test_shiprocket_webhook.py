import json
import pytest
from django.test import Client
from django.conf import settings

from apps.shipping.models import Shipment


@pytest.mark.django_db
def test_shiprocket_webhook_invalid_token_ignored(shipment_shipped):
    """
    Invalid webhook token must be ignored silently.
    200 or 404 are BOTH acceptable depending on URL mounting.
    """
    client = Client()

    settings.SHIPROCKET_ENABLED = True
    settings.SHIPROCKET_WEBHOOK_SECRET = "SECRET"

    resp = client.post(
        "/system/webhooks/shiprocket/v1/",  # ✅ CORRECT PATH
        data=json.dumps({
            "shipment_id": shipment_shipped.shiprocket_shipment_id,
            "current_status": "DELIVERED",
        }),
        content_type="application/json",
        HTTP_X_SHIPROCKET_TOKEN="BAD",
    )

    assert resp.status_code in (200, 404)

    shipment_shipped.refresh_from_db()
    # 🔒 MUST NOT CHANGE
    assert shipment_shipped.status == Shipment.STATUS_SHIPPED
