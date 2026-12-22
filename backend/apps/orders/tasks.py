from celery import shared_task
from apps.common.kafka_client import get_kafka_producer


@shared_task
def send_kafka_test_message(message):
    producer = get_kafka_producer()
    producer.send("test_topic", {"msg": message})
    producer.flush()
    return f"Sent: {message}"
