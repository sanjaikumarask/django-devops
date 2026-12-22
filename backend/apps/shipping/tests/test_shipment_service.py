import pytest
from unittest.mock import patch

from apps.shipping.services import ShipmentService
from apps.shipping.models import Shipment
from apps.orders.models import VendorOrder


@pytest.mark.django_db
def test_request_shipment_idempotent(shipment_created):
    """
    request_shipment ONLY updates Shipment.
    VendorOrder is NOT touched here by design.
    """
    service = ShipmentService()

    service.request_shipment(shipment_created.id)
    service.request_shipment(shipment_created.id)

    shipment_created.refresh_from_db()
    shipment_created.vendor_order.refresh_from_db()

    assert shipment_created.status == Shipment.STATUS_REQUESTED
    # 🔒 IMPORTANT: vendor order stays PACKED
    assert shipment_created.vendor_order.status == VendorOrder.STATUS_PACKED


@pytest.mark.django_db
@patch("apps.shipping.shiprocket.ShiprocketService.create_shipment")
@patch("apps.shipping.shiprocket.ShiprocketService.assign_awb")
def test_fulfill_shipment_success(
    mock_awb,
    mock_create,
    shipment_requested,
    settings,
):
    settings.SHIPROCKET_ENABLED = True

    mock_create.return_value = {
        "shiprocket_order_id": "O1",
        "shiprocket_shipment_id": "S1",
    }

    mock_awb.return_value = {
        "awb_code": "AWB1",
        "courier_name": "X",
        "provider_status": "OK",
    }

    service = ShipmentService()
    shipment = service.fulfill_shipment(shipment_requested.id)

    shipment.refresh_from_db()
    shipment.vendor_order.refresh_from_db()

    assert shipment.status == Shipment.STATUS_SHIPPED
    assert shipment.awb_code == "AWB1"
    assert shipment.vendor_order.status == VendorOrder.STATUS_SHIPPED
