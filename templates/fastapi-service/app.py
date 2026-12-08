import os
import uuid

from fastapi import FastAPI, Request

app = FastAPI(title="__SERVICE_NAME__")


@app.middleware("http")
async def request_id(request: Request, call_next):
    request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
    response = await call_next(request)
    response.headers["x-request-id"] = request_id
    return response


@app.get("/health")
def health():
    return {"status": "healthy", "service": "__SERVICE_NAME__"}
