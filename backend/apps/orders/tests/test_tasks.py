import pytest

from apps.orders.tasks import send_kafka_test_message


def test_send_kafka_test_message_success(mocker):
    producer = mocker.Mock()

    mocker.patch(
        "apps.orders.tasks.get_kafka_producer",
        return_value=producer,
    )

    result = send_kafka_test_message("hello")

    producer.send.assert_called_once_with(
        "test_topic",
        {"msg": "hello"},
    )
    producer.flush.assert_called_once()

    assert result == "Sent: hello"



def test_send_kafka_test_message_kafka_failure(mocker):
    producer = mocker.Mock()
    producer.send.side_effect = RuntimeError("Kafka down")

    mocker.patch(
        "apps.orders.tasks.get_kafka_producer",
        return_value=producer,
    )

    with pytest.raises(RuntimeError):
        send_kafka_test_message("boom")



def test_send_kafka_test_message_flush_failure(mocker):
    producer = mocker.Mock()
    producer.flush.side_effect = RuntimeError("Flush failed")

    mocker.patch(
        "apps.orders.tasks.get_kafka_producer",
        return_value=producer,
    )

    with pytest.raises(RuntimeError):
        send_kafka_test_message("flush")
