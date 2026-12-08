import json
import logging
import os
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import Response
from prometheus_client import CollectorRegistry, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field

SERVICE_NAME = "order-service"
DEV_MODE = os.getenv("DEV_MODE", "false").lower() == "true"
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(SERVICE_NAME)
METRICS = CollectorRegistry()
REQUESTS = Counter("http_requests_total", "HTTP requests", ["service", "method", "path", "status"], registry=METRICS)
LATENCY = Histogram("http_request_duration_seconds", "Request latency", ["service"], registry=METRICS)
app = FastAPI(title="Order Service", version="0.1.0")
orders = {}


class OrderCreate(BaseModel):
    product_id: str = Field(min_length=2, max_length=40)
    quantity: int = Field(gt=0, le=100)


@app.middleware("http")
async def telemetry(request: Request, call_next):
    request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
    started = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - started
    LATENCY.labels(SERVICE_NAME).observe(elapsed)
    REQUESTS.labels(SERVICE_NAME, request.method, request.url.path, str(response.status_code)).inc()
    logger.info(json.dumps({"event": "request", "service": SERVICE_NAME,
                            "method": request.method, "path": request.url.path,
                            "status": response.status_code, "duration_ms": round(elapsed * 1000, 2),
                            "request_id": request_id}))
    response.headers["x-request-id"] = request_id
    return response


@app.get("/health")
def health():
    return {"status": "healthy", "service": SERVICE_NAME}


@app.get("/ready")
def ready():
    return {"status": "ready", "service": SERVICE_NAME}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(METRICS), media_type="text/plain; version=0.0.4")


@app.post("/api/orders", status_code=201)
def create_order(payload: OrderCreate):
    order_id = str(uuid.uuid4())
    record = {"id": order_id, "product_id": payload.product_id, "quantity": payload.quantity,
              "status": "created"}
    orders[order_id] = record
    return record


@app.get("/api/orders/{order_id}")
def get_order(order_id: str):
    return orders.get(order_id, {"id": order_id, "status": "not-found"})
