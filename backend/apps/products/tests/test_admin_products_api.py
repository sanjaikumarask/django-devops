import pytest
from django.urls import reverse
from decimal import Decimal


@pytest.mark.django_db
def test_non_admin_cannot_create_product(api_client, normal_user):
    api_client.force_authenticate(normal_user)

    url = reverse("admin-products-list")
    resp = api_client.post(
        url,
        {
            "sku": "FAIL-1",
            "name": "Should Fail",
            "price": "10.00",
        },
        format="json",
    )

    assert resp.status_code in (401, 403)


@pytest.mark.django_db
def test_admin_can_create_product(api_client, admin_user, vendor_user, category):
    api_client.force_authenticate(admin_user)

    vendor = vendor_user.vendor
    url = reverse("admin-products-list")

    resp = api_client.post(
        url,
        {
            "vendor": vendor.id,
            "sku": "ADMIN-1",
            "name": "Admin Product",
            "price": "25.50",
            "category": category.id,
            "is_active": True,
        },
        format="json",
    )

    assert resp.status_code in (200, 201)
    assert resp.data["sku"] == "ADMIN-1"
