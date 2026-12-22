import pytest
from django.db import IntegrityError

from apps.shipping.models import Shipment


@pytest.mark.django_db
def test_one_shipment_per_vendor_order(vendor_order_packed):
    Shipment.objects.create(vendor_order=vendor_order_packed)

    with pytest.raises(IntegrityError):
        Shipment.objects.create(vendor_order=vendor_order_packed)
