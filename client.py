import time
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


def send_with_retries(order, key, max_attempts=5):
    for attempt in range(1, max_attempts + 1):
        response = send_order(order, key)
        print("attempt", attempt, response.status_code)

        if response.status_code in (200,201):
            return response

        if 400 <= response.status_code < 500:
            return response

        time.sleep(attempt)

    return response


key = str(uuid.uuid4())
result = send_with_retries(order, key)
print("final:", result.status_code)