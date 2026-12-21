import json
import threading
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, StrictInt

PRODUCTS_FILE = Path(__file__).resolve().parents[2] / "data" / "products.json"
PRODUCTS = {p["id"]: p for p in json.loads(PRODUCTS_FILE.read_text(encoding="utf-8"))}

ORDERS: dict[str, dict] = {}
PAYMENTS: dict[str, dict] = {}
IDEMPOTENCY: dict[str, str] = {}  # Idempotency-Key -> payment_id
LOCK = threading.Lock()


class Item(BaseModel):
    model_config = ConfigDict(extra="forbid")
    product_id: str
    quantity: StrictInt = Field(ge=1, le=100)


class OrderIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[Item] = Field(min_length=1, max_length=20)
