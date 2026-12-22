import pytest
from decimal import Decimal
from django.core.exceptions import ValidationError

from apps.orders.models import Order
from apps.orders.models.vendor_order import VendorOrder


@pytest.mark.django_db
def test_vendor_order_valid_transition(vendor):
    order = Order.objects.create()

    vo = VendorOrder.objects.create(
        order=order,
        vendor=vendor,
        subtotal=Decimal("100"),
        commission=Decimal("20"),
        vendor_earning=Decimal("80"),
    )

    vo.status = VendorOrder.STATUS_ACCEPTED
    vo.save()

    vo.refresh_from_db()
    assert vo.status == VendorOrder.STATUS_ACCEPTED


@pytest.mark.django_db
def test_vendor_order_invalid_transition(vendor):
    order = Order.objects.create()

    vo = VendorOrder.objects.create(
        order=order,
        vendor=vendor,
        subtotal=Decimal("100"),
        commission=Decimal("20"),
        vendor_earning=Decimal("80"),
    )

    vo.status = VendorOrder.STATUS_SHIPPED

    with pytest.raises(ValidationError):
        vo.save()


@pytest.mark.django_db
def test_vendor_order_immutable_fields(vendor):
    order = Order.objects.create()

    vo = VendorOrder.objects.create(
        order=order,
        vendor=vendor,
        subtotal=Decimal("100"),
        commission=Decimal("20"),
        vendor_earning=Decimal("80"),
    )

    vo.subtotal = Decimal("200")

    with pytest.raises(ValidationError):
        vo.save()


@pytest.mark.django_db
def test_vendor_order_terminal_state(vendor):
    order = Order.objects.create()

    vo = VendorOrder.objects.create(
        order=order,
        vendor=vendor,
        subtotal=Decimal("100"),
        commission=Decimal("20"),
        vendor_earning=Decimal("80"),
        status=VendorOrder.STATUS_DELIVERED,
    )

    assert vo.is_terminal is True
