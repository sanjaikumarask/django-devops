import pytest
from django.core.exceptions import ValidationError
from django.utils.timezone import now, timedelta

from apps.inventory.services.reservation import (
    reserve_stock,
    release_reservation,
    expire_reservations,
)
from apps.inventory.models import Inventory, InventoryReservation
from apps.products.models import Product
from apps.vendors.models import Vendor
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_reserve_stock_success():
    user = User.objects.create_user(username="u1", password="pass")
    vendor = Vendor.objects.create(
        owner=user,
        name="Vendor",
        email="v@test.com",
        phone="9999999999",
        is_active=True,
        is_approved=True,
        is_verified=True,
    )

    product = Product.objects.create(
        vendor=vendor,
        name="P1",
        sku="SKU-1",
        price=100,
        is_active=True,
        is_approved=True,
    )

    inventory = Inventory.objects.get(product=product, vendor=vendor)
    inventory.total_stock = 10
    inventory.save()

    reservation = reserve_stock(
        product=product,
        vendor=vendor,
        quantity=2,
        order_id=1,
        expires_at=now() + timedelta(minutes=10),
    )

    inventory.refresh_from_db()

    assert reservation.quantity == 2
    assert inventory.reserved_stock == 2


@pytest.mark.django_db
def test_reserve_stock_idempotent():
    user = User.objects.create_user(username="u2", password="pass")
    vendor = Vendor.objects.create(
        owner=user,
        name="Vendor",
        email="v@test.com",
        phone="9999999999",
        is_active=True,
        is_approved=True,
        is_verified=True,
    )

    product = Product.objects.create(
        vendor=vendor,
        name="P2",
        sku="SKU-2",
        price=100,
        is_active=True,
        is_approved=True,
    )

    inventory = Inventory.objects.get(product=product, vendor=vendor)
    inventory.total_stock = 10
    inventory.save()

    r1 = reserve_stock(
        product=product,
        vendor=vendor,
        quantity=2,
        order_id=99,
        expires_at=now() + timedelta(minutes=10),
    )

    r2 = reserve_stock(
        product=product,
        vendor=vendor,
        quantity=2,
        order_id=99,
        expires_at=now() + timedelta(minutes=10),
    )

    assert r1.id == r2.id


@pytest.mark.django_db
def test_reserve_stock_quantity_mismatch_raises():
    user = User.objects.create_user(username="u3", password="pass")
    vendor = Vendor.objects.create(
        owner=user,
        name="Vendor",
        email="v@test.com",
        phone="9999999999",
        is_active=True,
        is_approved=True,
        is_verified=True,
    )

    product = Product.objects.create(
        vendor=vendor,
        name="P3",
        sku="SKU-3",
        price=100,
        is_active=True,
        is_approved=True,
    )

    inventory = Inventory.objects.get(product=product, vendor=vendor)
    inventory.total_stock = 10
    inventory.save()

    reserve_stock(
        product=product,
        vendor=vendor,
        quantity=2,
        order_id=5,
        expires_at=now() + timedelta(minutes=10),
    )

    with pytest.raises(ValidationError):
        reserve_stock(
            product=product,
            vendor=vendor,
            quantity=3,
            order_id=5,
            expires_at=now() + timedelta(minutes=10),
        )
