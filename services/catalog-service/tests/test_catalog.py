import os
import importlib.util
from pathlib import Path

os.environ["DEV_MODE"] = "true"
from fastapi.testclient import TestClient
module_path = Path(__file__).resolve().parents[1] / "app" / "main.py"
spec = importlib.util.spec_from_file_location("catalog_main", module_path)
catalog_main = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog_main)
app = catalog_main.app

client = TestClient(app, raise_server_exceptions=False)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_request_id():
    response = client.get("/api/products", headers={"x-request-id": "test-request"})
    assert response.headers["x-request-id"] == "test-request"


def test_metrics():
    assert client.get("/metrics").status_code == 200


def test_controlled_failure():
    response = client.post("/dev/fail")
    assert response.status_code == 500
