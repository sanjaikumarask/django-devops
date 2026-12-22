import pytest
from django.urls import reverse

@pytest.mark.django_db
def test_admin_product_list(auth_admin_client, product):
    res = auth_admin_client.get(
        reverse("adminpanel:admin-products")
    )
    assert res.status_code == 200
    assert len(res.data) >= 1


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
