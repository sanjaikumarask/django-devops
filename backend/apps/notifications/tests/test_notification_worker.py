import pytest
from unittest.mock import MagicMock, patch
from decimal import Decimal

from apps.notifications.worker import run_notification_worker
from apps.orders.models import Order, OrderItem
from apps.billing.models import Invoice


class FakeKafkaMessage:
    def __init__(self, value):
        self.value = value


@pytest.fixture
def order(db):
    return Order.objects.create(
        total_amount=Decimal("500.00"),
        notification_sent=False,
        order_status="CONFIRMED",
    )


@pytest.fixture
def order_items(order):
    OrderItem.objects.create(
        order=order,
        name="Item A",
        qty=2,
        price=Decimal("100.00"),
    )

@pytest.fixture
def invoice(db, order):
    return Invoice.objects.create(
        order=order,                     # REQUIRED
        invoice_id="INV-001",
        amount=order.total_amount,       # REQUIRED (NOT NULL)
        pdf_file=None,
    )




@patch("apps.notifications.worker.publish")
@patch("apps.notifications.worker.push_order_update")
@patch("apps.notifications.worker.EmailMultiAlternatives")
@patch("apps.notifications.worker.get_consumer")
def test_notification_worker_success(
    mock_get_consumer,
    mock_email_cls,
    mock_push_ws,
    mock_publish,
    db,
    order,
    order_items,
    invoice,
):
    # -------------------
    # Arrange Kafka input
    # -------------------
    payload = {
        "email": "user@test.com",
        "order_id": order.id,
        "invoice_id": invoice.invoice_id,
        "name": "John",
        "total": "500.00",
    }

    fake_consumer = [
        FakeKafkaMessage(payload)
    ]
    mock_get_consumer.return_value = fake_consumer

    # -------------------
    # Mock email
    # -------------------
    email_instance = MagicMock()
    mock_email_cls.return_value = email_instance

    # -------------------
    # Act
    # -------------------
    run_notification_worker()

    # -------------------
    # Assert email
    # -------------------
    mock_email_cls.assert_called_once()
    email_instance.send.assert_called_once()

    # -------------------
    # Assert order updated
    # -------------------
    order.refresh_from_db()
    assert order.notification_sent is True
    assert order.order_status == "COMPLETED"

    # -------------------
    # Assert websocket push
    # -------------------
    mock_push_ws.assert_called_once_with(
        order.id,
        {
            "event": "notification.sent",
            "order_id": order.id,
        },
    )

    # -------------------
    # Assert kafka publish
    # -------------------
    mock_publish.assert_called_once_with(
        "notification.sent",
        {
            "order_id": order.id,
            "invoice_id": invoice.invoice_id,
            "email": "user@test.com",
        },
    )


@patch("apps.notifications.worker.get_consumer")
def test_notification_worker_skips_if_already_sent(
    mock_get_consumer,
    db,
    order,
):
    order.notification_sent = True
    order.save(update_fields=["notification_sent"])

    payload = {
        "email": "user@test.com",
        "order_id": order.id,
        "invoice_id": "INV-001",
    }

    mock_get_consumer.return_value = [FakeKafkaMessage(payload)]

    with patch("apps.notifications.worker.EmailMultiAlternatives") as mock_email:
        run_notification_worker()

    mock_email.assert_not_called()



@patch("apps.notifications.worker.get_consumer")
def test_notification_worker_invalid_payload_is_ignored(
    mock_get_consumer,
    db,
):
    payload = {
        "email": "user@test.com",  # missing order_id, invoice_id
    }

    mock_get_consumer.return_value = [FakeKafkaMessage(payload)]

    with patch("apps.notifications.worker.EmailMultiAlternatives") as mock_email:
        run_notification_worker()

    mock_email.assert_not_called()




@patch("apps.notifications.worker.publish")
@patch("apps.notifications.worker.get_consumer")
@patch("apps.notifications.worker.EmailMultiAlternatives")
def test_notification_worker_email_failure_does_not_update_order(
    mock_email_cls,
    mock_get_consumer,
    mock_publish,
    db,
    order,
):
    payload = {
        "email": "user@test.com",
        "order_id": order.id,
        "invoice_id": "INV-001",
        "total": "100",
    }

    mock_get_consumer.return_value = [FakeKafkaMessage(payload)]

    email_instance = MagicMock()
    email_instance.send.side_effect = RuntimeError("SMTP down")
    mock_email_cls.return_value = email_instance

    run_notification_worker()

    order.refresh_from_db()
    assert order.notification_sent is False
