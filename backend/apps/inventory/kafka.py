"""
Kafka utilities for inventory service.
Separated for clean mocking in tests.
"""

from apps.common.kafka_client import get_consumer as _get_consumer


def get_consumer(topic: str, group_id: str = "inventory_group"):
    """
    Returns a Kafka consumer connected to the configured broker.
    In tests this function can be patched directly.
    """
    return _get_consumer(topic, group_id=group_id)
