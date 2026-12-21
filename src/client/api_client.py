"""Лёгкий клиент Shop API (ПР № 6)."""
import os

import httpx

BASE_URL = os.getenv("SHOP_BASE_URL", "http://127.0.0.1:8000")
API_KEY = os.getenv("SHOP_API_KEY", "demo-buyer")  # учебное значение, не секрет
TIMEOUT = 5.0


class ClientError(Exception):
    def __init__(self, status: int, code: str, message: str, request_id: str = ""):
        super().__init__(f"{status} {code}: {message} (request_id={request_id})")
        self.status, self.code, self.request_id = status, code, request_id


def _request(method: str, path: str, headers: dict | None = None, json: dict | None = None) -> dict:
    """Один HTTP-запрос: таймаут, разбор ответа и ошибок. Ключи не печатаются."""
    all_headers = {"X-API-Key": API_KEY, **(headers or {})}
    try:
        response = httpx.request(
            method, BASE_URL + path, headers=all_headers, json=json, timeout=TIMEOUT
        )
    except httpx.TimeoutException:
        raise ClientError(0, "timeout", "Сервер не ответил вовремя") from None
    except httpx.TransportError:
        raise ClientError(0, "unavailable", "Нет связи с сервером") from None
    if response.is_success:
        return response.json()
    try:
        error = response.json()["error"]
    except (ValueError, KeyError):
        error = {"code": "bad_response", "message": "Неожиданный ответ"}
    raise ClientError(response.status_code, error["code"], error["message"],
                      error.get("request_id", ""))


def create_order(product_id: str, quantity: int = 1) -> dict:
    """Создать заказ. Цену и сумму считает сервер. Сам не повторяет запрос."""
    body = {"items": [{"product_id": product_id, "quantity": quantity}]}
    return _request("POST", "/orders", json=body)


def get_order(order_id: str) -> dict:
    """Прочитать заказ. Чтение безопасно повторять."""
    return _request("GET", f"/orders/{order_id}")


def pay_order(order_id: str, idempotency_key: str) -> dict:
    """Начать оплату. При таймауте повторять с тем же idempotency_key."""
    headers = {"Idempotency-Key": idempotency_key}
    return _request("POST", f"/orders/{order_id}/payment", headers=headers)
