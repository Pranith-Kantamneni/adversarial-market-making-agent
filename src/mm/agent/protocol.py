"""Stable agent boundary; tournament-specific serialization belongs only here."""

from dataclasses import dataclass
from typing import Protocol, Sequence

from mm.exchange.models import Fill, Order


@dataclass(frozen=True, slots=True)
class MarketState:
    timestamp: int
    best_bid: int | None
    best_ask: int | None
    bid_size: int
    ask_size: int
    last_trade_price: int | None = None


class Agent(Protocol):
    def on_tick(self, state: MarketState) -> Sequence[Order]: ...
    def on_fill(self, fill: Fill) -> None: ...


class MockAdapter:
    def __init__(self, agent: Agent) -> None:
        self.agent = agent

    def tick(self, state: MarketState) -> Sequence[Order]:
        return self.agent.on_tick(state)


class OfficialAdapter:
    """Boundary for the official challenge wire format.

    TODO: map the official input/output schema here once the tournament SDK is
    published. No strategy or exchange code should depend on that schema.
    """

    def __init__(self, agent: Agent) -> None:
        self.agent = agent

