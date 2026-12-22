import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_public_can_list_products(api_client, product):
    url = reverse("products-list")
    resp = api_client.get(url)

    assert resp.status_code == 200
    assert len(resp.data) == 1
    assert resp.data[0]["name"] == product.name
    assert "available_stock" in resp.data[0]
