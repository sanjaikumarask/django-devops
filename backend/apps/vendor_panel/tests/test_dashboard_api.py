import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_vendor_dashboard_basic(auth_client):
    url = reverse("vendor-dashboard")

    res = auth_client.get(url)
    assert res.status_code == 200

    data = res.json()

    assert "kpis" in data
    assert "alerts" in data
    assert "charts" in data

    assert data["kpis"]["total_orders"] == 0
    assert data["kpis"]["revenue"] == 0.0   # 🔴 FIXED
