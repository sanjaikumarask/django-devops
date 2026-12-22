import pytest
from unittest.mock import patch

from apps.shipping.tasks import fulfill_shipment_task
from apps.shipping.models import Shipment


@pytest.mark.django_db
@patch("apps.shipping.services.ShipmentService.fulfill_shipment")
def test_task_skips_terminal_shipment(mock_fulfill, shipment_created, settings):
    settings.SHIPROCKET_ENABLED = True

    shipment_created.status = Shipment.STATUS_CANCELLED
    shipment_created.save()

    fulfill_shipment_task(shipment_created.id)
    mock_fulfill.assert_not_called()
