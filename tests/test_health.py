from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_ok() -> None:
    r = client.get("/health", headers={"X-Request-ID": "test-123"})
    assert r.status_code == 200
    j = r.json()
    assert j["status"] == "ok"


def test_version_ok() -> None:
    r = client.get("/version")
    assert r.status_code == 200
