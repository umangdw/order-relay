import uuid
import httpx

BASE_URL = "http://127.0.0.1:8000"

def send_order(order, key):
    return httpx.post(
        BASE_URL + "/orders",
        json=order,
        headers={"Idempotency-Key": key},
    )

order = {
    "table": "12",
    "items": [{"name": "Burger", "quantity": 2, "price_cents": 1500}],
}

key = str(uuid.uuid4())

for attempt in range(3):
    response = send_order(order, key)
    print("attempt", attempt + 1, response.status_code)