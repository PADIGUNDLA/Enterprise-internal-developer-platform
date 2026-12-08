import json
import os
import re
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = BASE_DIR.parent
TEMPLATE_DIR = WORKSPACE_ROOT / "templates" / "fastapi-service"
DB_PATH = Path(os.getenv("DEVOPSHUB_DB", str(WORKSPACE_ROOT / "devopshub.db")))
DEV_MODE = os.getenv("DEV_MODE", "false").lower() == "true"

app = FastAPI(title="DevOpsHub Developer Portal", version="0.1.0")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def db() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with db() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS services (
                id TEXT PRIMARY KEY,
                name TEXT UNIQUE NOT NULL,
                owner TEXT NOT NULL,
                repository TEXT NOT NULL,
                tier TEXT NOT NULL,
                description TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS incidents (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                severity TEXT NOT NULL,
                status TEXT NOT NULL,
                affected_service TEXT NOT NULL,
                opened_at TEXT NOT NULL,
                resolved_at TEXT,
                recovery_notes TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS security_results (
                id TEXT PRIMARY KEY,
                service TEXT NOT NULL,
                scanner TEXT NOT NULL,
                critical INTEGER NOT NULL,
                high INTEGER NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        existing = connection.execute("SELECT COUNT(*) FROM services").fetchone()[0]
        if existing == 0:
            connection.execute(
                "INSERT INTO services VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("catalog-demo", "catalog-service", "platform-team", "local/catalog-service",
                 "tier-1", "Product catalog API", utcnow()),
            )
            connection.execute(
                "INSERT INTO services VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("order-demo", "order-service", "commerce-team", "local/order-service",
                 "tier-1", "Order processing API", utcnow()),
            )


init_db()


class ServiceCreate(BaseModel):
    name: str = Field(pattern=r"^[a-z][a-z0-9-]{2,39}$")
    owner: str = Field(min_length=2, max_length=80)
    repository: str = Field(min_length=3, max_length=200)
    tier: str = Field(pattern=r"^tier-[1-3]$")
    description: str = Field(min_length=3, max_length=500)


class IncidentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    severity: str = Field(pattern=r"^(low|medium|high|critical)$")
    affected_service: str = Field(min_length=2, max_length=80)
    recovery_notes: str = Field(default="", max_length=2000)


class IncidentUpdate(BaseModel):
    status: str = Field(pattern=r"^(open|investigating|resolved)$")
    recovery_notes: str = Field(min_length=0, max_length=2000)


@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
    response = await call_next(request)
    response.headers["x-request-id"] = request_id
    return response


@app.get("/", response_class=HTMLResponse)
def overview(request: Request):
    with db() as connection:
        services = [dict(row) for row in connection.execute("SELECT * FROM services ORDER BY name")]
        incidents = [dict(row) for row in connection.execute(
            "SELECT * FROM incidents ORDER BY opened_at DESC"
        )]
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "services": services, "incidents": incidents, "dev_mode": DEV_MODE},
    )


@app.get("/health")
def health():
    return {"status": "healthy", "service": "devopshub-portal"}


@app.get("/ready")
def readiness():
    try:
        with db() as connection:
            connection.execute("SELECT 1").fetchone()
        return {"status": "ready", "database": "available"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"database unavailable: {exc}") from exc


@app.get("/metrics")
def metrics():
    return JSONResponse(content=generate_latest().decode("utf-8"),
                        media_type=CONTENT_TYPE_LATEST)


@app.get("/api/services")
def list_services():
    with db() as connection:
        return [dict(row) for row in connection.execute("SELECT * FROM services ORDER BY name")]


@app.post("/api/services", status_code=201)
def register_service(payload: ServiceCreate):
    record_id = str(uuid.uuid4())
    try:
        with db() as connection:
            connection.execute(
                "INSERT INTO services VALUES (?, ?, ?, ?, ?, ?, ?)",
                (record_id, payload.name, payload.owner, payload.repository, payload.tier,
                 payload.description, utcnow()),
            )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail="service name already exists") from exc
    return {"id": record_id, "name": payload.name, "status": "registered"}


@app.post("/api/scaffold", status_code=201)
def scaffold_service(payload: ServiceCreate):
    if not re.fullmatch(r"[a-z][a-z0-9-]{2,39}", payload.name):
        raise HTTPException(status_code=400, detail="invalid service name")
    output_root = (WORKSPACE_ROOT / "generated").resolve()
    destination = (output_root / payload.name).resolve()
    if destination.parent != output_root:
        raise HTTPException(status_code=400, detail="unsafe destination")
    output_root.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise HTTPException(status_code=409, detail="service directory already exists")
    if not TEMPLATE_DIR.exists():
        raise HTTPException(status_code=500, detail="application template is missing")
    destination.mkdir()
    app_file = (TEMPLATE_DIR / "app.py").read_text(encoding="utf-8")
    app_file = app_file.replace("__SERVICE_NAME__", payload.name)
    (destination / "app.py").write_text(app_file, encoding="utf-8")
    (destination / "requirements.txt").write_text(
        "fastapi==0.115.6\nuvicorn[standard]==0.34.0\nprometheus-client==0.21.1\n",
        encoding="utf-8",
    )
    (destination / "Dockerfile").write_text(
        "FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\n"
        "RUN pip install --no-cache-dir -r requirements.txt\nCOPY app.py .\n"
        "RUN useradd --create-home appuser && chown -R appuser /app\n"
        "USER appuser\nCMD [\"uvicorn\", \"app:app\", \"--host\", \"0.0.0.0\", \"--port\", \"8000\"]\n",
        encoding="utf-8",
    )
    register_service(payload)
    return {"name": payload.name, "path": str(destination.relative_to(WORKSPACE_ROOT))}


@app.get("/api/incidents")
def list_incidents():
    with db() as connection:
        return [dict(row) for row in connection.execute(
            "SELECT * FROM incidents ORDER BY opened_at DESC"
        )]


@app.post("/api/incidents", status_code=201)
def create_incident(payload: IncidentCreate):
    record_id = str(uuid.uuid4())
    opened_at = utcnow()
    with db() as connection:
        connection.execute(
            "INSERT INTO incidents VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (record_id, payload.title, payload.severity, "open", payload.affected_service,
             opened_at, None, payload.recovery_notes),
        )
    return {"id": record_id, "status": "open", "opened_at": opened_at}


@app.patch("/api/incidents/{incident_id}")
def update_incident(incident_id: str, payload: IncidentUpdate):
    with db() as connection:
        row = connection.execute("SELECT id FROM incidents WHERE id = ?", (incident_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="incident not found")
        resolved_at = utcnow() if payload.status == "resolved" else None
        connection.execute(
            "UPDATE incidents SET status=?, recovery_notes=?, resolved_at=? WHERE id=?",
            (payload.status, payload.recovery_notes, resolved_at, incident_id),
        )
    return {"id": incident_id, "status": payload.status, "resolved_at": resolved_at}


@app.get("/api/incidents/mttr")
def mttr():
    with db() as connection:
        rows = connection.execute(
            "SELECT opened_at, resolved_at FROM incidents "
            "WHERE resolved_at IS NOT NULL"
        ).fetchall()
    durations = []
    for row in rows:
        opened = datetime.fromisoformat(row["opened_at"])
        resolved = datetime.fromisoformat(row["resolved_at"])
        durations.append((resolved - opened).total_seconds() / 60)
    return {
        "resolved_incidents": len(durations),
        "mttr_minutes": round(sum(durations) / len(durations), 2) if durations else None,
        "method": "Mean time to recovery from actual incident timestamps",
    }


@app.post("/api/incidents/detect")
def detect_incident():
    record_id = str(uuid.uuid4())
    with db() as connection:
        connection.execute(
            "INSERT INTO incidents VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (record_id, "Catalog readiness probe failed", "high", "open", "catalog-service",
             utcnow(), None, "Health detection created by local simulation."),
        )
    return {"id": record_id, "status": "open", "detection": "simulated"}


@app.get("/api/finops/estimate")
def finops_estimate(cpu: float = 0.5, memory_gb: float = 0.5,
                    cpu_rate: float = 0.03, memory_rate: float = 0.004):
    if cpu < 0 or memory_gb < 0 or cpu_rate < 0 or memory_rate < 0:
        raise HTTPException(status_code=400, detail="rates and resources must be non-negative")
    estimate = cpu * cpu_rate + memory_gb * memory_rate
    return {
        "estimate_per_hour_usd": round(estimate, 6),
        "disclaimer": "Hypothetical estimate only; not an actual cloud bill",
    }


@app.get("/api/security/results")
def security_results():
    with db() as connection:
        return [dict(row) for row in connection.execute(
            "SELECT * FROM security_results ORDER BY created_at DESC"
        )]

