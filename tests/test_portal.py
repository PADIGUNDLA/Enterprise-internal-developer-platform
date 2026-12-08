import os
import tempfile

fd, db_path = tempfile.mkstemp(suffix=".db")
os.close(fd)
os.environ["DEVOPSHUB_DB"] = db_path

from fastapi.testclient import TestClient
from portal.app import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "healthy"


def test_register_and_list_service():
    payload = {
        "name": "test-service",
        "owner": "platform",
        "repository": "local/test-service",
        "tier": "tier-2",
        "description": "Test service",
    }
    response = client.post("/api/services", json=payload)
    assert response.status_code == 201
    names = [service["name"] for service in client.get("/api/services").json()]
    assert "test-service" in names


def test_incident_lifecycle_and_mttr():
    created = client.post("/api/incidents", json={
        "title": "Test outage",
        "severity": "high",
        "affected_service": "test-service",
    })
    assert created.status_code == 201
    incident_id = created.json()["id"]
    updated = client.patch(f"/api/incidents/{incident_id}", json={
        "status": "resolved",
        "recovery_notes": "Restarted local service",
    })
    assert updated.status_code == 200
    assert client.get("/api/incidents/mttr").json()["resolved_incidents"] == 1


def test_finops_estimate_is_disclaimed():
    response = client.get("/api/finops/estimate?cpu=1&memory_gb=2")
    assert response.status_code == 200
    assert "not an actual cloud bill" in response.json()["disclaimer"]
