"""Independent pre-trade controls. Strategies cannot submit directly to an exchange."""

from dataclasses import dataclass
import math

from mm.exchange.models import Order, OrderSide


@dataclass(frozen=True, slots=True)
class RiskConfig:
    max_inventory: int = 100
    max_order_size: int = 20
    max_notional: int = 100_000
    price_band_ticks: int = 500
    max_messages_per_tick: int = 10
    max_drawdown: int = 10_000


@dataclass(slots=True)
class RiskState:
    inventory: int = 0
    cash: int = 0
    peak_equity: int = 0
    messages_this_tick: int = 0
    kill_switch: bool = False


class RiskGate:
    def __init__(self, config: RiskConfig) -> None:
        self.config = config
        self.state = RiskState()

    def begin_tick(self) -> None:
        self.state.messages_this_tick = 0

    def mark_to_market(self, mid: int) -> None:
        equity = self.state.cash + self.state.inventory * mid
        self.state.peak_equity = max(self.state.peak_equity, equity)
        if self.state.peak_equity - equity > self.config.max_drawdown:
            self.state.kill_switch = True

    def approve(self, order: Order, reference_price: int) -> Order | None:
        c, s = self.config, self.state
        if s.kill_switch or s.messages_this_tick >= c.max_messages_per_tick:
            return None
        if order.price <= 0 or not math.isfinite(float(order.price)):
            return None
        if abs(order.price - reference_price) > c.price_band_ticks:
            return None
        quantity = min(order.quantity, c.max_order_size)
        if order.side is OrderSide.BUY:
            quantity = min(quantity, max(0, c.max_inventory - s.inventory))
        else:
            quantity = min(quantity, max(0, c.max_inventory + s.inventory))
        quantity = min(quantity, c.max_notional // max(1, order.price))
        if quantity <= 0:
            return None
        s.messages_this_tick += 1
        return Order(order.order_id, order.trader_id, order.side, order.price, quantity, order.timestamp,
                     order.order_type, order.latency_ticks)

