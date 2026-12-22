# backend/apps/common/kafka_client.py

import json
import os
import time
from kafka import KafkaProducer, KafkaConsumer

KAFKA_BROKER = os.environ.get("KAFKA_BROKER_URL", "redpanda:9092")

_producer_instance = None


def get_producer() -> KafkaProducer:
    global _producer_instance

    if _producer_instance is not None:
        return _producer_instance

    try:
        _producer_instance = KafkaProducer(
            bootstrap_servers=KAFKA_BROKER,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            retries=3,
            max_block_ms=2000,  # 2s max wait
            request_timeout_ms=5000,
        )
        print(f"[kafka_client] ✅ Producer connected to {KAFKA_BROKER}")
        return _producer_instance
    except Exception as e:
        print(f"[kafka_client] ❌ Producer failed to connect to {KAFKA_BROKER}: {e}")
        return None


def publish(topic: str, message: dict) -> None:
    producer = get_producer()
    try:
        producer.send(topic, message)
        producer.flush()
        print(f"[kafka_client] ✅ Published to {topic}: {message}")
    except Exception as e:
        print("[kafka_client] ❌ Publish failed:", e)


def get_consumer(topics, group_id: str) -> KafkaConsumer:
    if isinstance(topics, str):
        topics = [topics]

    while True:
        try:
            consumer = KafkaConsumer(
                *topics,
                bootstrap_servers=KAFKA_BROKER,
                group_id=group_id,
                value_deserializer=lambda v: json.loads(v.decode("utf-8")),
                auto_offset_reset="earliest",
                enable_auto_commit=True,
                request_timeout_ms=30000,
            )
            print(f"[kafka_client] ✅ Consumer connected on {topics}")
            return consumer
        except Exception as e:
            print(f"[kafka_client] ❌ Consumer failing to connect on {topics}, retrying in 5s... Error: {e}")
            time.sleep(5)


# ✅ IMPORTANT: backward-compatible alias
def get_kafka_producer():
    return get_producer()