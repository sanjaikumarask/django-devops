import pytest
from decimal import Decimal
from rest_framework.test import APIClient
from rest_framework import status


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_create_order_success(mocker, api_client):
    mock_order = mocker.Mock()
    mock_order.id = 1
    mock_order.total_amount = Decimal("100.00")
    mock_order.order_status = "DRAFT"
    mock_order.payment_status = "PENDING"
    mock_order.delivery_status = "NOT_SHIPPED"
    mock_order.created_at = "2025-01-01T00:00:00Z"
    mock_order.user = None
    mock_order.guest_id = "guest-123"

    serializer_instance = mocker.Mock()
    serializer_instance.is_valid.return_value = True
    serializer_instance.save.return_value = mock_order

    mocker.patch(
        "apps.orders.api_create.OrderCreateSerializer",
        return_value=serializer_instance,
    )

    mocker.patch(
        "apps.common.kafka_client.get_producer"
    )
    mocker.patch(
        "apps.notifications.utils.get_producer"
    )

    response = api_client.post(
        "/api/orders/create/",
        data={"dummy": "payload"},
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["id"] == 1
    assert response.data["total_amount"] == 100.0




@pytest.mark.django_db
def test_create_order_serializer_error_returns_400(
    mocker, api_client
):
    serializer_instance = mocker.Mock()
    serializer_instance.is_valid.return_value = True
    serializer_instance.save.side_effect = ValueError("Boom")

    mocker.patch(
        "apps.orders.api_create.OrderCreateSerializer",
        return_value=serializer_instance,
    )

    response = api_client.post(
        "/api/orders/create/",
        data={"bad": "data"},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "error" in response.data



@pytest.mark.django_db
def test_kafka_failure_does_not_fail_checkout(
    mocker, api_client
):
    mock_order = mocker.Mock(
        id=1,
        total_amount=Decimal("50.00"),
        order_status="DRAFT",
        payment_status="PENDING",
        delivery_status="NOT_SHIPPED",
        created_at="2025-01-01T00:00:00Z",
        user=None,
        guest_id=None,
    )

    serializer_instance = mocker.Mock()
    serializer_instance.is_valid.return_value = True
    serializer_instance.save.return_value = mock_order

    mocker.patch(
        "apps.orders.api_create.OrderCreateSerializer",
        return_value=serializer_instance,
    )

    producer = mocker.Mock()
    producer.send.side_effect = RuntimeError("Kafka down")

    mocker.patch(
        "apps.common.kafka_client.get_producer",
        return_value=producer,
    )
    mocker.patch(
        "apps.notifications.utils.get_producer",
        return_value=producer,
    )

    response = api_client.post(
        "/api/orders/create/",
        data={"ok": "data"},
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["id"] == 1


@pytest.mark.django_db
def test_create_order_validation_error(api_client):
    response = api_client.post(
        "/api/orders/create/",
        data={},  # invalid payload
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
