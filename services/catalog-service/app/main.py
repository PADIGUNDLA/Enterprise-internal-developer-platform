import json
import logging
import os
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import Response
from prometheus_client import CollectorRegistry, Counter, Histogram, generate_latest

SERVICE_NAME = "catalog-service"
DEV_MODE = os.getenv("DEV_MODE", "false").lower() == "true"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(SERVICE_NAME)
METRICS = CollectorRegistry()
REQUESTS = Counter("http_requests_total", "HTTP requests", ["service", "method", "path", "status"], registry=METRICS)
LATENCY = Histogram("http_request_duration_seconds", "Request latency", ["service"], registry=METRICS)
app = FastAPI(title="Catalog Service", version="0.1.0")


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


@app.get("/api/products")
def products():
    return [
        {"id": "p-100", "name": "Local Developer Laptop", "price": 0.0, "currency": "USD"},
        {"id": "p-200", "name": "Test Kubernetes Cluster", "price": 0.0, "currency": "USD"},
    ]


@app.post("/dev/fail")
def fail():
    if not DEV_MODE:
        return Response(status_code=404)
    raise RuntimeError("controlled catalog failure")
