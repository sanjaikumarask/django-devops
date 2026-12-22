import pytest
from apps.shipping.shiprocket import ShiprocketService, ShiprocketError


def test_invalid_phone_raises():
    service = ShiprocketService()
    with pytest.raises(ShiprocketError):
        service._normalize_phone("12345")
