import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_public_can_list_products(api_client, product):
    url = reverse("products-list")
    resp = api_client.get(url)

    assert resp.status_code == 200
    assert resp.data["count"] == 1
    assert len(resp.data["results"]) == 1
    item = resp.data["results"][0]
    assert item["name"] == product.name
    assert "available_stock" in item
