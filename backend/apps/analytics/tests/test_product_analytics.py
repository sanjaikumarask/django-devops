import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_top_products(admin_user, order_item):
    client = APIClient()
    client.force_authenticate(admin_user)

    res = client.get("/api/analytics/products/top/")

    assert res.status_code == 200
    assert len(res.data) == 1
    assert res.data[0]["total_sold"] == 2
