import pytest
from decimal import Decimal
from django.urls import reverse
from django.contrib.auth import get_user_model

from apps.products.models import Product
from apps.vendors.models import Vendor

User = get_user_model()


@pytest.mark.django_db
def test_cart_add_missing_guest_id(client):
    res = client.post(
        reverse("cart:add"),
        {"product_id": 1},
        format="json",
    )
    assert res.status_code == 400
    assert res.data["detail"] == "guest_id required"


@pytest.mark.django_db
def test_cart_list_guest(client, redis_mock):
    # Mock Redis cart
    redis_mock.hgetall.return_value = {
        "SKU-1": (
            '{"sku":"SKU-1","qty":2,"price":"100.00",'
            '"vendor_id":1,"product_id":1,"name":"P","image_url":null}'
        )
    }

    # ✅ REQUIRED: create owner user
    owner = User.objects.create_user(
        username="vendor_owner",
        email="vendor@test.com",
        password="test123",
    )

    # ✅ REQUIRED: create vendor WITH owner
    vendor = Vendor.objects.create(
        owner=owner,
        name="Test Vendor",
        email="vendor@test.com",
        is_active=True,
        is_verified=True,
    )

    # ✅ REQUIRED: product MUST have vendor
    Product.objects.create(
        vendor=vendor,
        sku="SKU-1",
        name="P",
        price=Decimal("100.00"),
        is_active=True,
        is_approved=True,
    )

    res = client.get(
        reverse("cart:list"),
        {"guest_id": "guest-1"},
    )

    assert res.status_code == 200
    assert res.data["total_amount"] == "200.00"
    assert len(res.data["items"]) == 1

    item = res.data["items"][0]
    assert item["sku"] == "SKU-1"
    assert item["qty"] == 2
    assert item["line_total"] == "200.00"


@pytest.mark.django_db
def test_cart_remove_item(client, redis_mock):
    res = client.post(
        reverse("cart:remove"),
        {"guest_id": "guest-1", "sku": "SKU-1"},
        format="json",
    )

    assert res.status_code == 200
    redis_mock.hdel.assert_called_once()


@pytest.mark.django_db
def test_cart_clear(client, redis_mock):
    res = client.post(
        reverse("cart:clear"),
        {"guest_id": "guest-1"},
        format="json",
    )

    assert res.status_code == 200
    redis_mock.delete.assert_called_once()
