import importlib.util
from pathlib import Path

from fastapi.testclient import TestClient
module_path = Path(__file__).resolve().parents[1] / "app" / "main.py"
spec = importlib.util.spec_from_file_location("order_main", module_path)
order_main = importlib.util.module_from_spec(spec)
spec.loader.exec_module(order_main)
app = order_main.app

client = TestClient(app)


def test_health():
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_create_order():
    response = client.post("/api/orders", json={"product_id": "p-100", "quantity": 2})
    assert response.status_code == 201
    assert response.json()["status"] == "created"


def test_request_validation():
    response = client.post("/api/orders", json={"product_id": "p", "quantity": 101})
    assert response.status_code == 422
