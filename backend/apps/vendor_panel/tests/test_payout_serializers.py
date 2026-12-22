import pytest
from decimal import Decimal

from django.contrib.auth import get_user_model

from apps.vendors.models import Vendor
from apps.vendor_panel.serializers.payout import (
    VendorPayoutSummarySerializer,
    VendorPayoutHistorySerializer,
)
from apps.vendor_panel.tests.helpers import create_valid_vendor_payout
from apps.payments.models import SettlementBatch


@pytest.mark.django_db
def test_payout_summary_formats_decimal_correctly():
    User = get_user_model()
    user = User.objects.create_user(
        username="vendor",
        email="v@test.com",
        password="pass1234",
    )
    vendor = Vendor.objects.create(owner=user, name="Vendor A")

    create_valid_vendor_payout(
        vendor=vendor,
        gross=Decimal("100.00"),
        commission=Decimal("10.00"),
    )

    serializer = VendorPayoutSummarySerializer(
        vendor=vendor
    )
    data = serializer.data

    assert data["pending_amount"] == "90.00"


@pytest.mark.django_db
def test_payout_summary_vendor_isolation():
    User = get_user_model()

    user1 = User.objects.create_user("v1", "v1@test.com", "pass")
    user2 = User.objects.create_user("v2", "v2@test.com", "pass")

    vendor1 = Vendor.objects.create(owner=user1, name="Vendor 1")
    vendor2 = Vendor.objects.create(owner=user2, name="Vendor 2")

    create_valid_vendor_payout(
        vendor=vendor1,
        gross=Decimal("100.00"),
        commission=Decimal("10.00"),
    )
    create_valid_vendor_payout(
        vendor=vendor2,
        gross=Decimal("999.00"),
        commission=Decimal("99.00"),
    )

    serializer = VendorPayoutSummarySerializer(vendor=vendor1)
    data = serializer.data

    assert data["pending_amount"] == "90.00"



@pytest.mark.django_db
def test_payout_history_aggregation():
    User = get_user_model()
    user = User.objects.create_user("vendor", "v@test.com", "pass")
    vendor = Vendor.objects.create(owner=user, name="Vendor")

    settlement = SettlementBatch.objects.create(
        period_start="2024-01-01",
        period_end="2024-01-07",
    )

    create_valid_vendor_payout(
        vendor=vendor,
        settlement_batch=settlement,
        gross=Decimal("200.00"),
        commission=Decimal("20.00"),
        status="PAID",
    )

    serializer = VendorPayoutHistorySerializer(
        settlement
    )
    data = serializer.data

    assert data["total_amount"] == "180.00"
    assert data["payouts_count"] == 1


@pytest.mark.django_db
def test_payout_summary_zero_case():
    User = get_user_model()
    user = User.objects.create_user("vendor", "v@test.com", "pass")
    vendor = Vendor.objects.create(owner=user, name="Vendor")

    serializer = VendorPayoutSummarySerializer(vendor=vendor)
    data = serializer.data

    assert data["pending_amount"] == "0.00"
