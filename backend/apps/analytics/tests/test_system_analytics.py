import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_system_health(admin_user, product, paid_order):
    client = APIClient()
    client.force_authenticate(admin_user)

    res = client.get("/api/analytics/system/health/")

    assert res.status_code == 200
    assert res.data["total_users"] >= 1
    assert res.data["total_orders"] >= 1
    assert res.data["total_products"] >= 1
