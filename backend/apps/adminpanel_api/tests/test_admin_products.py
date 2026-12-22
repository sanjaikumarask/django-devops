import pytest
from django.urls import reverse

@pytest.mark.django_db
def test_admin_product_list(auth_admin_client, product):
    res = auth_admin_client.get(
        reverse("admin-products-list")
    )
    assert res.status_code == 200
    products = (
        res.data["results"]
        if isinstance(res.data, dict)
        else res.data
    )
    assert any(item["id"] == product.id for item in products)


@pytest.mark.django_db
def test_admin_approve_product(auth_admin_client, product):
    res = auth_admin_client.post(
        reverse(
            "adminpanel:admin-approve-product",
            args=[product.id],
        )
    )
    assert res.status_code == 200

    product.refresh_from_db()
    assert product.is_approved is True
