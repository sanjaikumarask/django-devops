import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_sales_summary_basic(admin_user, paid_order, old_paid_order):
    client = APIClient()
    client.force_authenticate(admin_user)

    res = client.get("/api/analytics/sales-summary/")

    assert res.status_code == 200
    assert res.data["monthly_revenue"] > 0
