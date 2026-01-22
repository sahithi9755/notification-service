import json
import os
import time
import pika
import logging

from src.core.idempotency_store import IdempotencyStore
from src.core.notification_dispatcher import NotificationDispatcher

from dotenv import load_dotenv
from pathlib import Path

# Load .env
env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=env_path)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", 5672))
QUEUE_NAME = os.getenv("RABBITMQ_QUEUE", "notifications")
DLQ_NAME = os.getenv("RABBITMQ_DLQ", "notifications_dlq")

MAX_RETRIES = 3


class NotificationConsumer:
    def __init__(self):
        self.store = IdempotencyStore()
        self.dispatcher = NotificationDispatcher()

        # 🔑 FIX: connect with retry loop
        self.connection = self._connect_rabbitmq()
        self.channel = self.connection.channel()

        self.channel.queue_declare(queue=QUEUE_NAME, durable=True)
        self.channel.queue_declare(queue=DLQ_NAME, durable=True)

    def _connect_rabbitmq(self):
        """
        Keep retrying until RabbitMQ is ready.
        Prevents container crash-loop.
        """
        while True:
            try:
                logger.info("Connecting to RabbitMQ...")
                connection = pika.BlockingConnection(
                    pika.ConnectionParameters(
                        host=RABBITMQ_HOST,
                        port=RABBITMQ_PORT,
                        heartbeat=600,
                        blocked_connection_timeout=300,
                    )
                )
                logger.info("Connected to RabbitMQ")
                return connection
            except pika.exceptions.AMQPConnectionError as e:
                logger.warning(f"RabbitMQ not ready yet: {e}")
                time.sleep(5)

    def start(self):
        logger.info("Notification Worker started. Waiting for messages...")

        self.channel.basic_qos(prefetch_count=1)
        self.channel.basic_consume(
            queue=QUEUE_NAME,
            on_message_callback=self._process_message
        )
        self.channel.start_consuming()

    def _process_message(self, ch, method, properties, body):
        event = json.loads(body)
        correlation_id = event.get("correlation_id")

        try:
            if self.store.is_processed(correlation_id):
                logger.info(f"Event {correlation_id} already processed. Skipping.")
                ch.basic_ack(delivery_tag=method.delivery_tag)
                return

            for attempt in range(1, MAX_RETRIES + 1):
                try:
                    self.dispatcher.dispatch(event)
                    self.store.mark_processed(correlation_id)

                    ch.basic_ack(delivery_tag=method.delivery_tag)
                    logger.info(f"Event {correlation_id} processed successfully.")
                    return

                except Exception as e:
                    logger.error(
                        f"Attempt {attempt} failed for event {correlation_id}: {e}"
                    )
                    time.sleep(2 ** attempt)

            # All retries failed → send to DLQ
            self.channel.basic_publish(
                exchange="",
                routing_key=DLQ_NAME,
                body=json.dumps(event),
                properties=pika.BasicProperties(delivery_mode=2)
            )

            logger.error(f"Event {correlation_id} moved to DLQ.")
            ch.basic_ack(delivery_tag=method.delivery_tag)

        except Exception as fatal_error:
            logger.critical(f"Fatal error: {fatal_error}")
            ch.basic_ack(delivery_tag=method.delivery_tag)
