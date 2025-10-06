from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_item_ok() -> None:
    payload = {
        "sku": "ABC_001",
        "name": "示例商品",
        "price": 12.5,
        "currency": "CNY",
        "quantity": 2,
    }
    r = client.post("/items", json=payload)
    assert r.status_code in (200, 201)


def test_create_item_validation_error() -> None:
    bad = {"sku": "x", "name": "y", "price": 0, "currency": "CNY", "quantity": 0}
    r = client.post("/items", json=bad)
    assert r.status_code in (400, 422)
