import httpx

BASE_URL = "http://127.0.0.1:8000"

order = {
    "table": "12",
    "items": [{"name": "Burger", "quantity": 2, "price_cents": 1500}],
}

response = httpx.post(
    BASE_URL + "/orders",
    json=order,
    headers={"Idempotency-Key": "key-2"},
)

print(response.status_code)
print(response.json())