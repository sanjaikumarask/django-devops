import pytest
from django.core.exceptions import ValidationError

from apps.shipping.models import Shipment
from apps.orders.models import VendorOrder


@pytest.mark.django_db
def test_shipment_default_state(shipment_created):
    assert shipment_created.status == Shipment.STATUS_CREATED
    assert shipment_created.vendor_order.status == VendorOrder.STATUS_PACKED


@pytest.mark.django_db
def test_valid_shipment_transition_to_requested(shipment_created):
    shipment_created.transition_to(Shipment.STATUS_REQUESTED)

    shipment_created.refresh_from_db()
    vo = shipment_created.vendor_order

    assert shipment_created.status == Shipment.STATUS_REQUESTED
    assert vo.status == VendorOrder.STATUS_SHIPPING_REQUESTED


@pytest.mark.django_db
def test_invalid_transition_from_created_to_shipped(shipment_created):
    with pytest.raises(ValidationError):
        shipment_created.transition_to(Shipment.STATUS_SHIPPED)


@pytest.mark.django_db
def test_transition_to_shipped_updates_vendor_order(shipment_created):
    shipment_created.transition_to(Shipment.STATUS_REQUESTED)
    shipment_created.transition_to(Shipment.STATUS_SHIPPED)

    shipment_created.refresh_from_db()
    vo = shipment_created.vendor_order

    assert shipment_created.status == Shipment.STATUS_SHIPPED
    assert vo.status == VendorOrder.STATUS_SHIPPED


@pytest.mark.django_db
def test_transition_to_delivered_updates_vendor_order(shipment_created):
    shipment_created.transition_to(Shipment.STATUS_REQUESTED)
    shipment_created.transition_to(Shipment.STATUS_SHIPPED)
    shipment_created.transition_to(Shipment.STATUS_DELIVERED)

    shipment_created.refresh_from_db()
    vo = shipment_created.vendor_order

    assert shipment_created.status == Shipment.STATUS_DELIVERED
    assert vo.status == VendorOrder.STATUS_DELIVERED


@pytest.mark.django_db
def test_terminal_state_cannot_transition(shipment_created):
    shipment_created.transition_to(Shipment.STATUS_REQUESTED)
    shipment_created.transition_to(Shipment.STATUS_SHIPPED)
    shipment_created.transition_to(Shipment.STATUS_DELIVERED)

    with pytest.raises(ValidationError):
        shipment_created.transition_to(Shipment.STATUS_RTO)
