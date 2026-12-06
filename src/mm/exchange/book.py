"""A small price-time-priority limit order book.

The book keeps all resting orders explicit. Matching consumes each order at most
once per transition, and the caller can reconcile fills against cash/inventory.
"""

from collections import defaultdict, deque
from dataclasses import dataclass
import math
from typing import Deque

from .models import Fill, Order, OrderSide


@dataclass(slots=True)
class Resting:
    order: Order
    remaining: int


class LimitOrderBook:
    def __init__(self) -> None:
        self._bids: dict[int, Deque[Resting]] = defaultdict(deque)
        self._asks: dict[int, Deque[Resting]] = defaultdict(deque)
        self._orders: dict[int, Resting] = {}

    def _validate(self, order: Order) -> None:
        if order.order_id in self._orders:
            raise ValueError("duplicate order id")
        if order.price <= 0 or order.quantity <= 0 or order.timestamp < 0:
            raise ValueError("invalid order")
        if not math.isfinite(float(order.price)):
            raise ValueError("non-finite price")

    def submit(self, order: Order) -> list[Fill]:
        self._validate(order)
        opposite = self._asks if order.side is OrderSide.BUY else self._bids
        own = self._bids if order.side is OrderSide.BUY else self._asks
        fills: list[Fill] = []
        incoming = order.quantity
        while incoming and opposite:
            best_price = min(opposite) if order.side is OrderSide.BUY else max(opposite)
            crosses = order.price >= best_price if order.side is OrderSide.BUY else order.price <= best_price
            if not crosses:
                break
            queue = opposite[best_price]
            while incoming and queue:
                resting = queue[0]
                qty = min(incoming, resting.remaining)
                fills.append(Fill(resting.order.order_id, order.order_id, best_price, qty,
                                  resting.order.trader_id, order.trader_id, order.timestamp, resting.order.side))
                incoming -= qty
                resting.remaining -= qty
                if resting.remaining == 0:
                    queue.popleft()
                    del self._orders[resting.order.order_id]
            if not queue:
                del opposite[best_price]
        if incoming:
            resting = Resting(order, incoming)
            own[order.price].append(resting)
            self._orders[order.order_id] = resting
        return fills

    def cancel(self, order_id: int) -> int:
        resting = self._orders.pop(order_id, None)
        if resting is None:
            return 0
        side_book = self._bids if resting.order.side is OrderSide.BUY else self._asks
        queue = side_book[resting.order.price]
        queue.remove(resting)
        if not queue:
            del side_book[resting.order.price]
        return resting.remaining

    @property
    def best_bid(self) -> int | None:
        return max(self._bids) if self._bids else None

    @property
    def best_ask(self) -> int | None:
        return min(self._asks) if self._asks else None

    def snapshot(self) -> dict[str, tuple[tuple[int, int], ...]]:
        return {
            "bids": tuple((p, sum(x.remaining for x in q)) for p, q in sorted(self._bids.items(), reverse=True)),
            "asks": tuple((p, sum(x.remaining for x in q)) for p, q in sorted(self._asks.items())),
        }

    def assert_uncrossed(self) -> None:
        if self.best_bid is not None and self.best_ask is not None:
            assert self.best_bid < self.best_ask
