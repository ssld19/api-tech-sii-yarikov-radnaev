from fastapi.testclient import TestClient

from src.app.main import app

client = TestClient(app)
BODY = {"items": [{"product_id": "p-mug", "quantity": 2}]}


def new_order():
    return client.post("/orders", json=BODY).json()


def pay(order_id, key):
    return client.post(f"/orders/{order_id}/payment", headers={"Idempotency-Key": key})


def test_total_is_counted_on_server():
    assert new_order()["total_minor"] == 90000


def test_client_total_and_missing_price_are_rejected():
    assert client.post("/orders", json={**BODY, "total_minor": 1}).status_code == 422
    body = {"items": [{"product_id": "p-noprice", "quantity": 1}]}
    assert client.post("/orders", json=body).json()["error"]["code"] == "price_unavailable"


def test_repeat_key_and_conflicts():
    order_id = new_order()["id"]
    first, second = pay(order_id, "k1"), pay(order_id, "k1")
    assert (first.status_code, second.status_code) == (201, 200)
    assert first.json()["id"] == second.json()["id"]
    assert pay(order_id, "k2").status_code == 409
    assert pay(new_order()["id"], "k1").status_code == 409
    client.post(f"/fake/payments/{first.json()['id']}/confirm")
    assert client.get(f"/orders/{order_id}").json()["status"] == "paid"
    assert client.post(f"/orders/{order_id}/cancel").status_code == 409


def test_error_format():
    error = client.get("/orders/nope").json()["error"]
    assert set(error) == {"code", "message", "request_id"}
