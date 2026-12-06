"""Seeded adversary primitives for held-out simulation scenarios."""

from dataclasses import dataclass
import random

from mm.exchange.models import Order, OrderSide


@dataclass(frozen=True, slots=True)
class Regime:
    name: str
    volatility: float
    informed_fraction: float
    liquidity: int


class Adversary:
    def __init__(self, seed: int, trader_id: str = "adv") -> None:
        self.rng = random.Random(seed)
        self.trader_id = trader_id
        self._next_id = 1

    def order(self, timestamp: int, mid: int, side: OrderSide | None = None) -> Order:
        chosen = side or (OrderSide.BUY if self.rng.random() < 0.5 else OrderSide.SELL)
        distance = 1 + self.rng.randrange(4)
        price = mid + distance if chosen is OrderSide.BUY else max(1, mid - distance)
        result = Order(self._next_id, self.trader_id, chosen, price, 1 + self.rng.randrange(4), timestamp)
        self._next_id += 1
        return result


class NoiseTrader(Adversary):
    pass


class InformedTrader(Adversary):
    def order(self, timestamp: int, mid: int, side: OrderSide | None = None) -> Order:
        return super().order(timestamp, mid, side or OrderSide.BUY)


class MomentumTrader(Adversary):
    def order(self, timestamp: int, mid: int, side: OrderSide | None = None) -> Order:
        return super().order(timestamp, mid, side or OrderSide.BUY)


class CompetingMM(Adversary):
    def order(self, timestamp: int, mid: int, side: OrderSide | None = None) -> Order:
        return super().order(timestamp, mid, side or (OrderSide.BUY if timestamp % 2 == 0 else OrderSide.SELL))

