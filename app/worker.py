import asyncio
import json
import logging
from aiokafka import AIOKafkaConsumer
from app.core.config import settings
from app.db.session import SessionLocal
from app.services.recovery import process_disruption

log = logging.getLogger(__name__)

async def main():
    consumer = AIOKafkaConsumer(
        "flight.disruption",
        bootstrap_servers=settings.kafka_bootstrap_servers,
        group_id="journey-recovery-worker",
        auto_offset_reset="earliest",
        enable_auto_commit=True,
    )
    await consumer.start()
    log.info("Recovery worker listening on flight.disruption")
    try:
        async for message in consumer:
            event = json.loads(message.value.decode())
            payload = event["payload"]
            db = SessionLocal()
            try:
                await process_disruption(
                    db,
                    payload["disruption_id"],
                    event["correlation_id"],
                )
                log.info("Processed event=%s", event["event_id"])
            except Exception:
                db.rollback()
                log.exception("Failed event=%s", event.get("event_id"))
            finally:
                db.close()
    finally:
        await consumer.stop()

if __name__ == "__main__":
    asyncio.run(main())
