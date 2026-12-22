import json
import pytest
from decimal import Decimal
from unittest.mock import patch, MagicMock
from django.urls import reverse

from apps.payments.models import Payment


@pytest.mark.django_db
@patch("apps.payments.webhooks.Client")
@patch("apps.payments.webhooks.mark_payment_success")
def test_razorpay_webhook_payment_captured(
    mock_mark_payment_success,
    mock_razorpay_client,
    client,
    order_with_two_vendors,
):
    """
    payment.captured webhook:
    - signature verified
    - order resolved
    - payment service invoked with correct arguments
    """

    order = order_with_two_vendors
    order.customer_info = {
        "razorpay_order_id": "order_razor_123",
        "email": "buyer@test.com",
    }
    order.total_amount = Decimal("200.00")
    order.save()

    payload = {
        "event": "payment.captured",
        "payload": {
            "payment": {
                "entity": {
                    "id": "pay_razor_123",
                    "order_id": "order_razor_123",
                    "amount": 20000,
                    "method": "card",
                    "email": "buyer@test.com",
                }
            }
        }
    }

    mock_client = MagicMock()
    mock_razorpay_client.return_value = mock_client
    mock_client.utility.verify_webhook_signature.return_value = True

    response = client.post(
        reverse("razorpay-webhook"),
        data=json.dumps(payload),
        content_type="application/json",
        HTTP_X_RAZORPAY_SIGNATURE="valid",
    )

    assert response.status_code == 200
    assert mock_mark_payment_success.call_count == 1

    # 🔑 Validate SERVICE CONTRACT (not payload shape)
    args, kwargs = mock_mark_payment_success.call_args

    assert kwargs["order_id"] == order.id
    assert kwargs["gateway"] == "razorpay"
    assert kwargs["gateway_order_id"] == "order_razor_123"
    assert kwargs["gateway_payment_id"] == "pay_razor_123"
    assert kwargs["method"] == "card"
    assert kwargs["payer_email"] == "buyer@test.com"
    assert kwargs["amount"] == Decimal("200")
    assert "raw_payload" in kwargs


@pytest.mark.django_db
@patch("apps.payments.webhooks.Client")
def test_razorpay_webhook_invalid_signature(
    mock_razorpay_client,
    client,
):
    """
    Invalid signature:
    - webhook ACKs (200)
    - NO payment created
    """

    mock_client = MagicMock()
    mock_razorpay_client.return_value = mock_client
    mock_client.utility.verify_webhook_signature.side_effect = Exception("bad sig")

    response = client.post(
        reverse("razorpay-webhook"),
        data=json.dumps({"event": "payment.captured"}),
        content_type="application/json",
        HTTP_X_RAZORPAY_SIGNATURE="bad",
    )

    assert response.status_code == 200
    assert Payment.objects.count() == 0


@pytest.mark.django_db
@patch("apps.payments.webhooks.Client")
@patch("apps.payments.webhooks.mark_payment_success")
def test_razorpay_webhook_idempotent(
    mock_mark_payment_success,
    mock_razorpay_client,
    client,
    order_with_two_vendors,
):
    """
    Duplicate webhook delivery:
    - webhook may call service multiple times
    - idempotency is enforced INSIDE the service
    """

    order = order_with_two_vendors
    order.customer_info = {
        "razorpay_order_id": "order_razor_dup",
        "email": "buyer@test.com",
    }
    order.total_amount = Decimal("100.00")
    order.save()

    payload = {
        "event": "payment.captured",
        "payload": {
            "payment": {
                "entity": {
                    "id": "pay_dup",
                    "order_id": "order_razor_dup",
                    "amount": 10000,
                    "method": "upi",
                    "email": "buyer@test.com",
                }
            }
        }
    }

    mock_client = MagicMock()
    mock_razorpay_client.return_value = mock_client
    mock_client.utility.verify_webhook_signature.return_value = True

    url = reverse("razorpay-webhook")

    client.post(url, json.dumps(payload), content_type="application/json", HTTP_X_RAZORPAY_SIGNATURE="sig")
    client.post(url, json.dumps(payload), content_type="application/json", HTTP_X_RAZORPAY_SIGNATURE="sig")

    # Webhook is allowed to call service twice
    assert mock_mark_payment_success.call_count == 2
