from uuid import uuid4

from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel, Field

app = FastAPI(title="Fake POS")

# In-memory storage: everything disappears when the server restarts.
orders = {}
# Remembers which idempotency key created which order.
idempotency_keys = {}
# A switch for testing: how many times the kitchen should crash after saving.
chaos = {"fail_after_save": 0}


class OrderItem(BaseModel):
    name: str
    quantity: int = Field(gt=0)
    price_cents: int = Field(ge=0)


class OrderIn(BaseModel):
    table: str
    items: list[OrderItem]


@app.post("/orders", status_code=201)
def create_order(
    order: OrderIn,
    response: Response,
    idempotency_key: str | None = Header(default=None),
):
    payload = order.model_dump()

    if idempotency_key is not None and idempotency_key in idempotency_keys:
        saved = idempotency_keys[idempotency_key]
        if saved["payload"] != payload:
            raise HTTPException(
                status_code=409,
                detail="This idempotency key was already used for a different order",
            )
        response.status_code = 200
        return orders[saved["order_id"]]

    order_id = str(uuid4())
    total = sum(item.quantity * item.price_cents for item in order.items)
    orders[order_id] = {
        "id": order_id,
        "table": order.table,
        "items": payload["items"],
        "total_cents": total,
        "status": "received",
    }
    if idempotency_key is not None:
        idempotency_keys[idempotency_key] = {"payload": payload, "order_id": order_id}
    if chaos["fail_after_save"] > 0:
        chaos["fail_after_save"] -= 1
        raise HTTPException(status_code=503, detail="Kitchen crashed after saving the order")
    return orders[order_id]


@app.get("/orders/{order_id}")
def get_order(order_id: str):
    if order_id not in orders:
        raise HTTPException(status_code=404, detail="Order not found")
    return orders[order_id]


@app.get("/orders")
def list_orders():
    return list(orders.values())


@app.post("/chaos/{n}")
def set_chaos(n: int):
    chaos["fail_after_save"] = n
    return chaos