import pytest
from apps.shipping.serializers import ShipmentSerializer


@pytest.mark.django_db
def test_shipment_serializer_basic(shipment_created):
    data = ShipmentSerializer(shipment_created).data

    assert data["id"] == shipment_created.id
    assert data["status"] == shipment_created.status
