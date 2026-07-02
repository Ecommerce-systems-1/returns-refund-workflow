import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture(autouse=True)
def setup_db(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    from app import database
    database.DB_PATH = str(tmp_path / "test.db")
    database.init_db()
    yield

@pytest.fixture
def client():
    return TestClient(app)

def test_create_return_success(client):
    r = client.post("/api/returns", json={
        "order_id": "ORD-001", "order_item_id": "ITEM-001", "reason": "DEFECTIVE"
    })
    assert r.status_code == 201
    data = r.json()
    assert data["status"] == "REQUESTED"
    assert data["refund_amount"] == 12.99

def test_create_return_changed_mind_has_fee(client):
    r = client.post("/api/returns", json={
        "order_id": "ORD-001", "order_item_id": "ITEM-001", "reason": "CHANGED_MIND"
    })
    assert r.status_code == 201
    assert r.json()["refund_amount"] == round(12.99 * 0.9, 2)

def test_duplicate_return_rejected(client):
    payload = {"order_id": "ORD-001", "order_item_id": "ITEM-001", "reason": "DEFECTIVE"}
    client.post("/api/returns", json=payload)
    r = client.post("/api/returns", json=payload)
    assert r.status_code == 409

def test_expired_return_window(client):
    # ORD-010 is 20 days ago, still valid. We need an order older than 30 days.
    # Seed a stale order directly
    from app.database import db_session
    with db_session() as conn:
        conn.execute("INSERT INTO orders VALUES ('ORD-OLD','C1','2020-01-01',99.0)")
        conn.execute("INSERT INTO order_items VALUES ('ITEM-OLD','ORD-OLD','Widget',1,99.0)")
    r = client.post("/api/returns", json={
        "order_id": "ORD-OLD", "order_item_id": "ITEM-OLD", "reason": "DEFECTIVE"
    })
    assert r.status_code == 422
    assert "window" in r.json()["detail"].lower()

def test_advance_state(client):
    r = client.post("/api/returns", json={
        "order_id": "ORD-001", "order_item_id": "ITEM-001", "reason": "DEFECTIVE"
    })
    ret_id = r.json()["id"]
    r2 = client.post(f"/api/returns/{ret_id}/advance")
    assert r2.status_code == 200
    assert r2.json()["status"] == "LABEL_ISSUED"

def test_advance_terminal_state_rejected(client):
    # Advance through all states
    r = client.post("/api/returns", json={
        "order_id": "ORD-001", "order_item_id": "ITEM-001", "reason": "DEFECTIVE"
    })
    ret_id = r.json()["id"]
    for _ in range(4):
        client.post(f"/api/returns/{ret_id}/advance")
    r_final = client.post(f"/api/returns/{ret_id}/advance")
    assert r_final.status_code == 422

def test_get_return_includes_events(client):
    r = client.post("/api/returns", json={
        "order_id": "ORD-001", "order_item_id": "ITEM-001", "reason": "DEFECTIVE"
    })
    ret_id = r.json()["id"]
    client.post(f"/api/returns/{ret_id}/advance")
    detail = client.get(f"/api/returns/{ret_id}").json()
    assert len(detail["events"]) == 1
    assert detail["events"][0]["to_status"] == "LABEL_ISSUED"