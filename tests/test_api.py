from fastapi.testclient import TestClient
from app import db
from app.main import app


def test_health_and_checkout_flow(tmp_path, monkeypatch):
    test_db = tmp_path / "test_logs.db"
    monkeypatch.setattr(db, "DB_PATH", test_db)
    db.init_db()

    client = TestClient(app)

    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    assert health_resp.json() == {"status": "ok"}

    fail_resp = client.get("/checkout?fail=true")
    assert fail_resp.status_code == 500

    errors_resp = client.get("/logs/errors?limit=5")
    assert errors_resp.status_code == 200
    errors = errors_resp.json()
    assert len(errors) >= 1
    assert errors[0]["endpoint"] == "/checkout"
    assert errors[0]["status_code"] == 500
