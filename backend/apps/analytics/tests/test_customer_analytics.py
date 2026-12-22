import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_customer_segments(admin_user, paid_order, old_paid_order):
    client = APIClient()
    client.force_authenticate(admin_user)

    res = client.get("/api/analytics/customers/segments/")

    assert res.status_code == 200
    assert "new_users" in res.data
    assert "repeat_customers" in res.data
    assert "churned_customers" in res.data
