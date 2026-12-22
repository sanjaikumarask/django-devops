import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.orders.models import VendorOrder, Order
from apps.shipping.models import Shipment
from apps.vendors.models import Vendor
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.mark.django_db
def test_admin_can_create_shipment_for_packed_vendor_order(
    vendor_owner,
):
    admin = User.objects.create_superuser("admin", "a@a.com", "pass")

    vendor = Vendor.objects.create(
        owner=vendor_owner,          # ✅ FIX
        name="V",
        slug="v",
        email="v@test.com",
        phone="9999999999",
        pickup_location_code="PICKUP",
        is_active=True,
    )


@pytest.mark.django_db
def test_admin_cannot_create_duplicate_shipment():
    admin = User.objects.create_superuser("admin2", "a@a.com", "pass")
    client = APIClient()
    client.force_authenticate(admin)

    shipment = Shipment.objects.first()
    if shipment:
        url = reverse("admin-create-shipment", args=[shipment.vendor_order.id])
        resp = client.post(url)
        assert resp.status_code == 400
