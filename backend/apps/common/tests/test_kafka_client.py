# apps/common/tests/test_kafka_client.py

import pytest
from unittest.mock import patch, MagicMock

import apps.common.kafka_client as kc


@pytest.fixture(autouse=True)
def reset_producer():
    kc._producer_instance = None
    yield
    kc._producer_instance = None


@patch("apps.common.kafka_client.KafkaProducer")
def test_get_producer_singleton(mock_producer):
    mock_instance = MagicMock()
    mock_producer.return_value = mock_instance

    p1 = kc.get_producer()
    p2 = kc.get_producer()

    assert p1 is p2
    mock_producer.assert_called_once()


@patch("apps.common.kafka_client.get_producer")
def test_publish_sends_and_flushes(mock_get_producer):
    producer = MagicMock()
    mock_get_producer.return_value = producer

    kc.publish("test-topic", {"a": 1})

    producer.send.assert_called_once_with("test-topic", {"a": 1})
    producer.flush.assert_called_once()


@patch("apps.common.kafka_client.KafkaConsumer")
def test_get_consumer_single_topic(mock_consumer):
    instance = MagicMock()
    mock_consumer.return_value = instance

    consumer = kc.get_consumer("orders", group_id="g1")

    assert consumer is instance
    mock_consumer.assert_called_once()
