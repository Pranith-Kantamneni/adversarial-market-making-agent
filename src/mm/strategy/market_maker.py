"""Adaptive market maker with a documented Avellaneda–Stoikov core."""

from collections import deque

from mm.agent.protocol import MarketState
from mm.exchange.models import Fill, Order, OrderSide

from .config import StrategyConfig
from .signals import OnlineSignals


class AdaptiveMarketMaker:
    """Quote around a reservation price and react to measured toxicity.

    In the continuous-time Avellaneda–Stoikov model, reservation price is
    ``r = mid - inventory * gamma * sigma^2 * horizon``. The optimal spread
    grows with risk aversion and variance. Here the online EWMA absolute move
    is a stable proxy for sigma, the horizon is normalized to one tick, and
    integer prices are rounded away from the mid so quotes cannot cross.
    """

    def __init__(self, trader_id: str = "mm", config: StrategyConfig | None = None) -> None:
        self.trader_id = trader_id
        self.config = config or StrategyConfig()
        self.signals = OnlineSignals(self.config.toxicity_window, self.config.ewma_alpha)
        self.inventory = 0
        self._next_order_id = 1
        self._cooldown = 0
        self._recent_toxicity: deque[float] = deque(maxlen=self.config.toxicity_window)
        self._spread_adjustment = 0.0

    def on_tick(self, state: MarketState) -> list[Order]:
        if state.best_bid is None or state.best_ask is None or state.best_bid >= state.best_ask:
            return []
        midpoint = (state.best_bid + state.best_ask) / 2.0
        if self.config.use_microprice:
            total_size = max(1, state.bid_size + state.ask_size)
            mid = (state.best_ask * state.bid_size + state.best_bid * state.ask_size) / total_size
        else:
            mid = midpoint
        signed_flow = 1 if state.last_trade_price is not None and state.last_trade_price >= mid else -1
        self.signals.update(mid, signed_flow)
        toxicity = self.signals.toxicity(state.bid_size, state.ask_size) if self.config.use_toxicity else 0.0
        self._recent_toxicity.append(toxicity)
        threshold = self._quantile(self._recent_toxicity, self.config.toxicity_quantile)
        if self._cooldown:
            self._cooldown -= 1
            return []
        if toxicity > max(0.65, threshold):
            self._cooldown = self.config.cooldown_ticks
            return self._one_sided_quote(state, mid, toxicity)
        sigma = max(self.config.tick_size, self.signals.volatility)
        inventory_term = self.inventory * self.config.inventory_aversion * sigma * sigma if self.config.use_inventory_skew else 0.0
        reservation = mid - inventory_term
        learning_term = self._spread_adjustment if self.config.use_learning else 0.0
        half = self.config.base_half_spread + int(round(sigma + learning_term + toxicity))
        bid = min(state.best_ask - self.config.tick_size, int(reservation - half))
        ask = max(state.best_bid + self.config.tick_size, int(reservation + half))
        if bid <= 0 or ask <= bid:
            return []
        size = max(1, int(self.config.max_quote_size * (1.0 - 0.6 * toxicity)))
        return [self._order(OrderSide.BUY, bid, size, state.timestamp), self._order(OrderSide.SELL, ask, size, state.timestamp)]

    def _one_sided_quote(self, state: MarketState, mid: float, toxicity: float) -> list[Order]:
        size = max(1, int(self.config.max_quote_size * (1.0 - toxicity)))
        if self.signals.imbalance > 0:
            return [self._order(OrderSide.SELL, max(state.best_bid + 1, int(mid)), size, state.timestamp)]
        return [self._order(OrderSide.BUY, min(state.best_ask - 1, int(mid)), size, state.timestamp)]

    def on_fill(self, fill: Fill) -> None:
        if fill.maker_trader_id == self.trader_id:
            self.inventory += fill.quantity if fill.maker_side is OrderSide.BUY else -fill.quantity
        if fill.taker_trader_id == self.trader_id:
            self.inventory += fill.quantity if fill.maker_side is OrderSide.SELL else -fill.quantity

    def learn_markout(self, markout: float) -> None:
        self.signals.add_markout(markout)
        bounded = max(-1.0, min(1.0, markout / max(1.0, self.config.base_half_spread)))
        if self.config.use_learning:
            self._spread_adjustment = max(-2.0, min(4.0, self._spread_adjustment + self.config.learning_rate * bounded))

    def _order(self, side: OrderSide, price: int, quantity: int, timestamp: int) -> Order:
        order = Order(self._next_order_id, self.trader_id, side, price, quantity, timestamp)
        self._next_order_id += 1
        return order

    @staticmethod
    def _quantile(values: deque[float], q: float) -> float:
        if not values:
            return 1.0
        ordered = sorted(values)
        return ordered[min(len(ordered) - 1, int(q * (len(ordered) - 1)))]
