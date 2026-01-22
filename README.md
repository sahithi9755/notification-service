# 📬 Notification Service (Async Event-Driven System)

A production-style **notification delivery system** built using **FastAPI, RabbitMQ, PostgreSQL, and Docker**.  
This project demonstrates **asynchronous processing, idempotency, retries, dead-letter queues, and containerized microservices**.

---

## 🚀 Features

- REST API built with **FastAPI**
- **RabbitMQ** for asynchronous message queuing
- Background **worker service** for notification processing
- **PostgreSQL-based idempotency** to prevent duplicate processing
- Automatic retries with exponential backoff
- **Dead Letter Queue (DLQ)** for failed messages
- Fully **Dockerized** using Docker Compose
- Strict request validation using **Pydantic**

---

## 🏗 Architecture
 Client (Postman)
|
v
FastAPI API (notification-api)
|
v
RabbitMQ Queue
|
v
Worker (notification-worker)
|
v
Notification Dispatcher
|
v
PostgreSQL (Idempotency Store)


---

## 📂 Project Structure

notification-service/
│
├── docker-compose.yml
│
├── notification-api/
│ ├── Dockerfile
│ ├── requirements.txt
│ └── src/
│ └── main.py
│
├── notification-worker/
│ ├── Dockerfile
│ ├── requirements.txt
│ └── src/
│ ├── main.py
│ ├── consumers/
│ │ └── notification_consumer.py
│ └── core/
│ ├── notification_dispatcher.py
│ └── idempotency_store.py
│
└── README.md


---

## ⚙️ Tech Stack

- **Backend**: FastAPI (Python)
- **Message Broker**: RabbitMQ
- **Database**: PostgreSQL
- **Worker Library**: Pika
- **Containerization**: Docker & Docker Compose

---

## 🧪 API Endpoint

### Send Notification

**POST** `/api/v1/notifications/send`

#### Request Body
```json
{
  "recipient_id": "user123",
  "notification_type": "email",
  "message_body": "Hello from RabbitMQ",
  "correlation_id": "3f7c2a9e-4d8b-4e71-9b35-8b8b7c41e6b2"
}

{
  "status": "queued",
  "correlation_id": "3f7c2a9e-4d8b-4e71-9b35-8b8b7c41e6b2"
}

HTTP Status: 202 Accepted

🔁 Idempotency

Each request contains a unique correlation_id

Processed IDs are stored in PostgreSQL

Duplicate messages are safely ignored

Guarantees exactly-once processing

💀 Dead Letter Queue (DLQ)

Messages that fail after retries are moved to notifications_dlq

Prevents message loss

Allows inspection and replay

🐳 Running the Project
Prerequisites

Docker

Docker Compose

Start Services
docker compose up --build

📜 Logs & Monitoring
Worker Logs
docker compose logs -f worker

API Logs
docker compose logs -f api

RabbitMQ Management UI
http://localhost:15672
username: guest
password: guest

✅ Sample Worker Log
Sending EMAIL to user123 with message: Hello from RabbitMQ
Event 3f7c2a9e-4d8b-4e71-9b35-8b8b7c41e6b2 processed successfully.