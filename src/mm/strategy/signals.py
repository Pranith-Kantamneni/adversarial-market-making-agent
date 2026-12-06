"""Online, bounded market signals used by the quoting policy."""

from collections import deque
import math


class OnlineSignals:
    def __init__(self, window: int, alpha: float) -> None:
        self.window = window
        self.alpha = min(1.0, max(1e-6, alpha))
        self.volatility = 0.0
        self._last_mid: float | None = None
        self._returns: deque[float] = deque(maxlen=window)
        self._flow: deque[int] = deque(maxlen=window)
        self._markouts: deque[float] = deque(maxlen=window)

    def update(self, mid: float | None, signed_flow: int = 0) -> None:
        if mid is not None and math.isfinite(mid) and self._last_mid is not None:
            change = mid - self._last_mid
            self.volatility = (1.0 - self.alpha) * self.volatility + self.alpha * abs(change)
            self._returns.append(change)
        if mid is not None and math.isfinite(mid):
            self._last_mid = mid
        self._flow.append(max(-1, min(1, signed_flow)))

    def add_markout(self, value: float) -> None:
        if math.isfinite(value):
            self._markouts.append(value)

    @property
    def imbalance(self) -> float:
        if not self._flow:
            return 0.0
        return sum(self._flow) / len(self._flow)

    @property
    def autocorrelation(self) -> float:
        values = list(self._flow)
        if len(values) < 2:
            return 0.0
        left, right = values[:-1], values[1:]
        return sum(a * b for a, b in zip(left, right)) / (len(values) - 1)

    def toxicity(self, bid_size: int, ask_size: int) -> float:
        total = max(1, bid_size + ask_size)
        book_imbalance = abs(bid_size - ask_size) / total
        flow = abs(self.imbalance)
        autocorr = max(0.0, self.autocorrelation)
        markout = 0.0
        if self._markouts:
            markout = min(1.0, abs(sum(self._markouts) / len(self._markouts)) / max(1.0, self.volatility))
        # Equal-weighted components make the signal explainable and bounded.
        return min(1.0, max(0.0, 0.25 * book_imbalance + 0.30 * flow + 0.20 * autocorr + 0.25 * markout))

