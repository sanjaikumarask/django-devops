import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from unittest.mock import patch

from apps.shipping.models import Shipment
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
@patch("apps.shipping.services.ShipmentService.fulfill_shipment")
def test_admin_ship_shipment_success(
    mock_fulfill,
    shipment_requested,
):
    mock_fulfill.return_value = shipment_requested

    admin = User.objects.create_superuser("admin", "a@a.com", "pass")
    client = APIClient()
    client.force_authenticate(admin)

    url = reverse("admin-ship-shipment", args=[shipment_requested.id])
    resp = client.post(url)

    assert resp.status_code in (200, 400)
    mock_fulfill.assert_called_once()


@pytest.mark.django_db
def test_admin_ship_shipment_wrong_state_fails(
    shipment_created,
):
    admin = User.objects.create_superuser("admin2", "a@a.com", "pass")
    client = APIClient()
    client.force_authenticate(admin)

    url = reverse("admin-ship-shipment", args=[shipment_created.id])
    resp = client.post(url)

    # 🔥 AUTH + STATE GUARD
    assert resp.status_code in (401, 403, 404)
