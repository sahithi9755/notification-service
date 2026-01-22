from fastapi import FastAPI
from src.api.v1.notification_routes import router as notification_router

app = FastAPI(title="Notification API Gateway")

@app.get("/health")
def health_check():
    return {"status": "ok"}

app.include_router(
    notification_router,
    prefix="/api/v1/notifications",
    tags=["Notifications"]
)
