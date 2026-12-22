import pytest

from apps.shipping.models import Shipment
from apps.orders.models import VendorOrder


@pytest.mark.django_db
def test_cancelled_shipment_cancels_vendor_order(shipment_created):
    shipment_created.transition_to(Shipment.STATUS_CANCELLED)

    shipment_created.refresh_from_db()
    vo = shipment_created.vendor_order

    assert shipment_created.status == Shipment.STATUS_CANCELLED
    assert vo.status == VendorOrder.STATUS_CANCELLED


@pytest.mark.django_db
def test_failed_shipment_cancels_vendor_order(shipment_created):
    shipment_created.transition_to(Shipment.STATUS_REQUESTED)
    shipment_created.transition_to(Shipment.STATUS_FAILED)

    shipment_created.refresh_from_db()
    vo = shipment_created.vendor_order

    assert shipment_created.status == Shipment.STATUS_FAILED
    assert vo.status == VendorOrder.STATUS_CANCELLED
