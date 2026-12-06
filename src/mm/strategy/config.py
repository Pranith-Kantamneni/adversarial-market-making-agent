"""Central strategy configuration; experiments vary this object, not code paths."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StrategyConfig:
    tick_size: int = 1
    base_half_spread: int = 2
    ewma_alpha: float = 0.08
    inventory_aversion: float = 0.04
    toxicity_window: int = 32
    toxicity_quantile: float = 0.8
    learning_rate: float = 0.05
    cooldown_ticks: int = 3
    max_quote_size: int = 8
    use_inventory_skew: bool = True
    use_microprice: bool = True
    use_toxicity: bool = True
    use_learning: bool = True
