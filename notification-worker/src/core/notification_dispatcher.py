import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NotificationDispatcher:
    def dispatch(self, event: dict):
        notification_type = event.get("notification_type")
        recipient_id = event.get("recipient_id")
        message_body = event.get("message_body")

        # 🔥 STEP 5.4: Force failure INSIDE WORKER (for DLQ testing)
        if "FAIL" in message_body:
            raise Exception("Simulated dispatch failure")

        if notification_type == "email":
            self._send_email(recipient_id, message_body)

        elif notification_type == "sms":
            self._send_sms(recipient_id, message_body)

        else:
            raise ValueError(f"Unsupported notification type: {notification_type}")

    def _send_email(self, recipient_id: str, message_body: str):
        logger.info(
            f"Sending EMAIL to {recipient_id} with message: {message_body}"
        )

    def _send_sms(self, recipient_id: str, message_body: str):
        logger.info(
            f"Sending SMS to {recipient_id} with message: {message_body}"
        )
