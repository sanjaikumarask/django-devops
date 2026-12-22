import pytest


@pytest.mark.django_db
def test_public_can_list_products(api_client, product):
    """
    Public endpoint should list approved & active products.
    """
    product.is_active = True
    product.is_approved = True
    product.save(update_fields=["is_active", "is_approved"])

    resp = api_client.get("/api/products/")
    assert resp.status_code == 200
    assert isinstance(resp.data, dict)
    assert isinstance(resp.data["results"], list)
    assert any(
        item["id"] == product.id
        for item in resp.data["results"]
    )


@pytest.mark.django_db
def test_products_endpoint_is_read_only(api_client, normal_user):
    """
    /api/products/ is READ ONLY.
    POST must return 405 regardless of authentication.
    """
    api_client.force_authenticate(user=normal_user)

    resp = api_client.post(
        "/api/products/",
        {
            "sku": "FAIL-1",
            "name": "Should Fail",
            "price": "9.00",
        },
        format="json",
    )

    assert resp.status_code == 405
