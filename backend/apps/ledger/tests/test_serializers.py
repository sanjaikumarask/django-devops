import pytest
from decimal import Decimal

from apps.ledger.serializers_admin import AdminVendorLedgerSerializer
from apps.ledger.serializers import VendorLedgerSerializer
from apps.ledger.models import VendorLedger


@pytest.mark.django_db
def test_admin_vendor_ledger_serializer_fields():
    ledger = VendorLedger(
        gross_amount=Decimal("100"),
        commission_amount=Decimal("10"),
        net_amount=Decimal("90"),
        status=VendorLedger.STATUS_PENDING,
    )

    data = AdminVendorLedgerSerializer(ledger).data

    assert "gross_amount" in data
    assert "net_amount" in data
    assert "status" in data
