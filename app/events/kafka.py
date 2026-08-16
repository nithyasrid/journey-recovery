import json
import logging
from aiokafka import AIOKafkaProducer, AIOKafkaConsumer
from app.core.config import settings

log = logging.getLogger(__name__)

async def publish(topic: str, event: dict):
    producer = AIOKafkaProducer(bootstrap_servers=settings.kafka_bootstrap_servers)
    await producer.start()
    try:
        await producer.send_and_wait(topic, json.dumps(event, default=str).encode())
    finally:
        await producer.stop()

async def consume(topic: str, group_id: str):
    consumer = AIOKafkaConsumer(
        topic,
        bootstrap_servers=settings.kafka_bootstrap_servers,
        group_id=group_id,
        auto_offset_reset="earliest",
        enable_auto_commit=True,
    )
    await consumer.start()
    return consumer
