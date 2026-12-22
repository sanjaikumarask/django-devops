import pytest
from decimal import Decimal

from apps.orders.worker import run_orders_worker
from apps.orders.models import Order


class FakeMsg:
    def __init__(self, value):
        self.value = value


def make_consumer(messages):
    def _consumer(*args, **kwargs):
        for m in messages:
            yield m
        return
    return _consumer


@pytest.mark.django_db
def test_worker_creates_order_and_publishes(mocker):
    order = Order.objects.create(
        total_amount=Decimal("100.00"),
        order_status=Order.STATUS_DRAFT,
    )

    messages = [
        FakeMsg(
            {
                "order_id": order.id,
                "total_amount": 100.0,
            }
        )
    ]

    mocker.patch(
        "apps.orders.worker.get_consumer",
        side_effect=lambda *a, **k: make_consumer(messages)(),
    )

    publish_mock = mocker.patch("apps.orders.worker.publish")

    run_orders_worker()

    order.refresh_from_db()
    assert order.order_status == Order.STATUS_CREATED

    publish_mock.assert_called_once_with(
        "payment.requested",
        {
            "order_id": order.id,
            "amount": 100.0,
        },
    )


@pytest.mark.django_db
def test_worker_skips_non_draft_order(mocker):
    order = Order.objects.create(
        total_amount=Decimal("100.00"),
        order_status=Order.STATUS_CREATED,
    )

    messages = [
        FakeMsg(
            {
                "order_id": order.id,
                "total_amount": 100.0,
            }
        )
    ]

    mocker.patch(
        "apps.orders.worker.get_consumer",
        side_effect=lambda *a, **k: make_consumer(messages)(),
    )

    publish_mock = mocker.patch("apps.orders.worker.publish")

    run_orders_worker()

    order.refresh_from_db()
    assert order.order_status == Order.STATUS_CREATED
    publish_mock.assert_not_called()



@pytest.mark.django_db
def test_worker_skips_missing_order(mocker):
    messages = [
        FakeMsg(
            {
                "order_id": 999999,
                "total_amount": 100.0,
            }
        )
    ]

    mocker.patch(
        "apps.orders.worker.get_consumer",
        side_effect=lambda *a, **k: make_consumer(messages)(),
    )

    publish_mock = mocker.patch("apps.orders.worker.publish")

    run_orders_worker()

    publish_mock.assert_not_called()



@pytest.mark.django_db
def test_worker_skips_invalid_message(mocker):
    order = Order.objects.create(
        total_amount=Decimal("100.00"),
        order_status=Order.STATUS_DRAFT,
    )

    messages = [
        FakeMsg({}),  # no order_id, no amount
    ]

    mocker.patch(
        "apps.orders.worker.get_consumer",
        side_effect=lambda *a, **k: make_consumer(messages)(),
    )

    publish_mock = mocker.patch("apps.orders.worker.publish")

    run_orders_worker()

    order.refresh_from_db()
    assert order.order_status == Order.STATUS_DRAFT
    publish_mock.assert_not_called()



@pytest.mark.django_db
def test_worker_idempotent_on_duplicate_events(mocker):
    order = Order.objects.create(
        total_amount=Decimal("100.00"),
        order_status=Order.STATUS_DRAFT,
    )

    messages = [
        FakeMsg({"order_id": order.id, "total_amount": 100.0}),
        FakeMsg({"order_id": order.id, "total_amount": 100.0}),
    ]

    mocker.patch(
        "apps.orders.worker.get_consumer",
        side_effect=lambda *a, **k: make_consumer(messages)(),
    )

    publish_mock = mocker.patch("apps.orders.worker.publish")

    run_orders_worker()

    order.refresh_from_db()
    assert order.order_status == Order.STATUS_CREATED
    assert publish_mock.call_count == 1





@pytest.mark.django_db
def test_worker_publish_failure_raises(mocker):
    order = Order.objects.create(
        total_amount=Decimal("100.00"),
        order_status=Order.STATUS_DRAFT,
    )

    messages = [
        FakeMsg({"order_id": order.id, "total_amount": 100.0}),
    ]

    mocker.patch(
        "apps.orders.worker.get_consumer",
        side_effect=lambda *a, **k: make_consumer(messages)(),
    )

    mocker.patch(
        "apps.orders.worker.publish",
        side_effect=RuntimeError("Kafka down"),
    )

    with pytest.raises(RuntimeError):
        run_orders_worker()
