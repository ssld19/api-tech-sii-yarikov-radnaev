from fastapi import FastAPI, Header, Query, Response

from .errors import ApiError, install_errors
from .store import IDEMPOTENCY, LOCK, ORDERS, PAYMENTS, PRODUCTS, OrderIn

app = FastAPI(title="Shop API", version="1.0.0")
install_errors(app)


def find_order(order_id: str) -> dict:
    order = ORDERS.get(order_id)
    if order is None:
        raise ApiError(404, "not_found", "Заказ не найден")
    return order


def count_total(data: OrderIn) -> int:
    total = 0
    for item in data.items:
        product = PRODUCTS.get(item.product_id)
        if product is None:
            raise ApiError(422, "unknown_product", "Такого товара нет")
        if product["price_minor"] is None:
            raise ApiError(422, "price_unavailable", "У товара нет цены")
        total += product["price_minor"] * item.quantity
    return total


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/orders", status_code=201)
def create_order(data: OrderIn):
    total = count_total(data)
    with LOCK:
        order_id = f"ord_{len(ORDERS) + 1}"
        ORDERS[order_id] = {
            "id": order_id,
            "status": "new",
            "items": [item.model_dump() for item in data.items],
            "total_minor": total,
            "currency": "RUB",
        }
    return ORDERS[order_id]


@app.get("/orders")
def list_orders(limit: int = Query(20, ge=1, le=100)):
    return {"items": list(ORDERS.values())[:limit]}


@app.get("/orders/{order_id}")
def get_order(order_id: str):
    return find_order(order_id)


@app.post("/orders/{order_id}/payment", status_code=201)
def pay_order(
    order_id: str,
    response: Response,
    idempotency_key: str = Header(min_length=1, max_length=100),
):
    with LOCK:
        order = find_order(order_id)
        if idempotency_key in IDEMPOTENCY:
            payment = PAYMENTS[IDEMPOTENCY[idempotency_key]]
            if payment["order_id"] != order_id:
                raise ApiError(409, "key_reused", "Ключ уже использован для другого заказа")
            response.status_code = 200
            return payment
        if order["status"] != "new":
            raise ApiError(409, "status_conflict", f"Нельзя платить из статуса {order['status']}")
        payment_id = f"pay_{len(PAYMENTS) + 1}"
        payment = {
            "id": payment_id,
            "order_id": order_id,
            "amount_minor": order["total_minor"],
            "provider": "fake",
            "status": "pending",
        }
        PAYMENTS[payment_id] = payment
        IDEMPOTENCY[idempotency_key] = payment_id
        order["status"] = "awaiting_payment"
        return payment


@app.post("/fake/payments/{payment_id}/confirm")
def confirm_payment(payment_id: str):
    """Имитация уведомления от платёжной системы (вебхука)."""
    with LOCK:
        payment = PAYMENTS.get(payment_id)
        if payment is None:
            raise ApiError(404, "not_found", "Платёж не найден")
        order = ORDERS[payment["order_id"]]
        if order["status"] == "cancelled":
            raise ApiError(409, "status_conflict", "Заказ отменён")
        payment["status"] = "succeeded"
        order["status"] = "paid"
        return order


@app.post("/orders/{order_id}/cancel")
def cancel_order(order_id: str):
    with LOCK:
        order = find_order(order_id)
        if order["status"] not in ("new", "awaiting_payment"):
            raise ApiError(409, "status_conflict", f"Нельзя отменить из статуса {order['status']}")
        order["status"] = "cancelled"
        return order
