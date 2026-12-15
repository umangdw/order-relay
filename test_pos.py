import pytest
from fastapi.testclient import TestClient

import pos

ORDER = {"table": "12", "items": [{"name": "Burger", "quantity": 2, "price_cents": 1500}]}
OTHER_ORDER = {"table": "5", "items": [{"name": "Salad", "quantity": 1, "price_cents": 900}]}


@pytest.fixture(autouse=True)
def clean_state():
    """Start every test with an empty POS."""
    pos.orders.clear()
    pos.idempotency_keys.clear()


@pytest.fixture
def client():
    return TestClient(pos.app)


def test_new_order_is_created_with_correct_total(client):
    response = client.post("/orders", json=ORDER)
    assert response.status_code == 201
    assert response.json()["total_cents"] == 3000


def test_same_key_and_same_order_does_not_create_a_duplicate(client):
    headers = {"Idempotency-Key": "abc-123"}
    first = client.post("/orders", json=ORDER, headers=headers)
    second = client.post("/orders", json=ORDER, headers=headers)

    assert first.status_code == 201
    assert second.status_code == 200
    assert first.json()["id"] == second.json()["id"]
    assert len(pos.orders) == 1


def test_same_key_with_a_different_order_is_rejected(client):
    headers = {"Idempotency-Key": "abc-123"}
    client.post("/orders", json=ORDER, headers=headers)
    response = client.post("/orders", json=OTHER_ORDER, headers=headers)

    assert response.status_code == 409
    assert len(pos.orders) == 1


def test_without_a_key_every_request_creates_a_new_order(client):
    client.post("/orders", json=ORDER)
    client.post("/orders", json=ORDER)
    assert len(pos.orders) == 2


def test_order_with_zero_quantity_is_rejected(client):
    bad_order = {"table": "1", "items": [{"name": "Burger", "quantity": 0, "price_cents": 1500}]}
    response = client.post("/orders", json=bad_order)
    assert response.status_code == 422


def test_list_orders_returns_every_order(client):
    client.post("/orders", json=ORDER)
    client.post("/orders", json=OTHER_ORDER)
    response = client.get("/orders")
    assert response.status_code == 200
    assert len(response.json()) == 2

def test_crash_after_save_then_retry_creates_one_order(client):
    pos.chaos["fail_after_save"] = 1
    headers = {"Idempotency-Key": "abc-123"}

    first = client.post("/orders", json=ORDER, headers=headers)
    second = client.post("/orders", json=ORDER, headers=headers)

    assert first.status_code == 503
    assert second.status_code == 200
    assert len(pos.orders) == 1