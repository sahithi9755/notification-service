from src.core.event_publisher import publish_event
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, UUID4
from enum import Enum

router = APIRouter()

class NotificationType(str, Enum):
    email = "email"
    sms = "sms"

class NotificationRequest(BaseModel):
    recipient_id: str
    message_body: str
    notification_type: NotificationType
    correlation_id: UUID4

@router.post("/send", status_code=202)
def send_notification(request: NotificationRequest):
    event = {
        "event_type": "NotificationRequested",
        "event_version": 1,
        "correlation_id": str(request.correlation_id),
        "recipient_id": request.recipient_id,
        "message_body": request.message_body,
        "notification_type": request.notification_type,
    }

    publish_event(event)

    return {"message": "Notification event published"}


