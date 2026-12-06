"""Exchange value objects. Prices and quantities are integer ticks/lots."""

from dataclasses import dataclass
from enum import Enum


class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"

    @property
    def sign(self) -> int:
        return 1 if self is OrderSide.BUY else -1


class OrderType(str, Enum):
    LIMIT = "limit"
    CANCEL = "cancel"


@dataclass(frozen=True, slots=True)
class Order:
    order_id: int
    trader_id: str
    side: OrderSide
    price: int
    quantity: int
    timestamp: int
    order_type: OrderType = OrderType.LIMIT
    latency_ticks: int = 0


@dataclass(frozen=True, slots=True)
class Fill:
    maker_order_id: int
    taker_order_id: int
    price: int
    quantity: int
    maker_trader_id: str
    taker_trader_id: str
    timestamp: int
    maker_side: OrderSide
