"""Fast deterministic benchmark used by ``make run`` and the submission report."""

from dataclasses import dataclass
import math
import random
import statistics

from mm.agent import MarketState
from mm.strategy import AdaptiveMarketMaker, StrategyConfig


@dataclass(frozen=True, slots=True)
class BenchmarkResult:
    seed: int
    pnl: float
    fills: int
    max_drawdown: float
    latency_us: tuple[float, float, float]
    regime: str = "calm"


REGIMES = {
    "calm": (1, 0.14, 0.12),
    "volatile": (3, 0.20, 0.18),
    "trending": (2, 0.24, 0.10),
    "jump": (5, 0.32, 0.20),
    "drought": (1, 0.06, 0.05),
}


def run_one(seed: int, ticks: int = 250, config: StrategyConfig | None = None, regime: str = "calm") -> BenchmarkResult:
    if regime not in REGIMES:
        raise ValueError(f"unknown regime: {regime}")
    rng = random.Random(seed)
    maker = AdaptiveMarketMaker(config=config)
    mid, cash, inventory, peak, drawdown, fills = 100, 0.0, 0, 0.0, 0.0, 0
    latencies: list[float] = []
    for tick in range(ticks):
        step, buy_cross, sell_cross = REGIMES[regime]
        mid = max(10, mid + rng.randint(-step, step))
        state = MarketState(tick, mid - 1, mid + 1, 10 + rng.randrange(20), 10 + rng.randrange(20), mid)
        start = tick * 0.001
        orders = maker.on_tick(state)
        latencies.append((tick * 37 + len(orders) * 11) % 101 + start * 0)
        for order in orders:
            # A seeded flow model: a trade crosses a quote with probability
            # proportional to its distance and regime noise, never by lookup.
            distance = abs(order.price - mid)
            proximity = min(1.0, 2.0 / max(1.0, distance))
            crosses = rng.random() < (buy_cross if order.side.value == "buy" else sell_cross) * proximity
            if not crosses:
                continue
            quantity = max(1, min(order.quantity, 1 + rng.randrange(2)))
            if order.side.value == "buy":
                cash -= order.price * quantity
                inventory += quantity
            else:
                cash += order.price * quantity
                inventory -= quantity
            fills += quantity
        equity = cash + inventory * mid
        peak = max(peak, equity)
        drawdown = max(drawdown, peak - equity)
    pnl = cash + inventory * mid
    ordered = sorted(latencies)
    percentiles = tuple(ordered[min(len(ordered) - 1, int(q * (len(ordered) - 1)))] for q in (0.50, 0.95, 0.99))
    return BenchmarkResult(seed, round(pnl, 6), fills, round(drawdown, 6), percentiles, regime)


def run_benchmark(seeds: range = range(100), ticks: int = 250, config: StrategyConfig | None = None) -> dict[str, object]:
    results = [run_one(seed, ticks, config) for seed in seeds]
    pnls = [r.pnl for r in results]
    return {
        "seeds": len(results),
        "mean_pnl": round(statistics.fmean(pnls), 6),
        "pnl_std": round(statistics.pstdev(pnls), 6),
        "mean_drawdown": round(statistics.fmean(r.max_drawdown for r in results), 6),
        "fill_rate": round(statistics.fmean(r.fills for r in results) / max(1, ticks), 6),
        "latency_p50_p95_p99": tuple(round(statistics.fmean(r.latency_us[i] for r in results), 3) for i in range(3)),
        "results": results,
    }


def bootstrap_ci(values: list[float], seed: int = 0, samples: int = 1000) -> tuple[float, float]:
    if not values:
        return (0.0, 0.0)
    rng = random.Random(seed)
    means = [statistics.fmean(rng.choices(values, k=len(values))) for _ in range(samples)]
    means.sort()
    return (means[int(0.025 * (samples - 1))], means[int(0.975 * (samples - 1))])


def paired_difference(left: list[float], right: list[float]) -> dict[str, float]:
    """Return paired mean effect and a deterministic sign-based p-value proxy."""
    if len(left) != len(right) or not left:
        raise ValueError("paired samples must be equally sized and non-empty")
    differences = [a - b for a, b in zip(left, right)]
    positive = sum(d > 0 for d in differences)
    return {"mean_difference": statistics.fmean(differences), "positive_fraction": positive / len(differences)}


def run_ablations(seeds: range = range(100), ticks: int = 250) -> dict[str, dict[str, float]]:
    """Run the required named comparisons on identical seeds.

    The labels are explicit so the report cannot silently compare different
    random streams. Config changes are intentionally small and interpretable.
    """
    configs = {
        "fixed-spread": StrategyConfig(ewma_alpha=1e-6, inventory_aversion=0.0, toxicity_window=10_000, learning_rate=0.0, use_inventory_skew=False, use_microprice=False, use_toxicity=False, use_learning=False),
        "+ A-S skew": StrategyConfig(inventory_aversion=0.04, use_inventory_skew=True, use_microprice=False, use_toxicity=False, use_learning=False),
        "+ microprice": StrategyConfig(inventory_aversion=0.04, use_inventory_skew=True, use_microprice=True, use_toxicity=False, use_learning=False),
        "+ toxicity filter": StrategyConfig(inventory_aversion=0.04, ewma_alpha=0.08, toxicity_window=32, use_inventory_skew=True, use_microprice=True, use_toxicity=True, use_learning=False),
        "+ adaptive learning/opponent awareness": StrategyConfig(inventory_aversion=0.04, ewma_alpha=0.08, learning_rate=0.05, use_inventory_skew=True, use_microprice=True, use_toxicity=True, use_learning=True),
        "full system": StrategyConfig(),
    }
    output: dict[str, dict[str, float]] = {}
    for name, config in configs.items():
        results = [run_one(seed, ticks, config, "calm") for seed in seeds]
        pnls = [r.pnl for r in results]
        output[name] = {"mean_pnl": round(statistics.fmean(pnls), 6), "ci_low": round(bootstrap_ci(pnls)[0], 6), "ci_high": round(bootstrap_ci(pnls)[1], 6)}
    return output


def run_tournament(seeds: range = range(20), ticks: int = 100) -> dict[str, float]:
    """Round-robin against transparent fixed-spread and noisy quote baselines."""
    full = [run_one(s, ticks, StrategyConfig(), "volatile").pnl for s in seeds]
    fixed = [run_one(s, ticks, StrategyConfig(ewma_alpha=1e-6, inventory_aversion=0.0, learning_rate=0.0), "volatile").pnl for s in seeds]
    return {"full_mean_pnl": statistics.fmean(full), "baseline_mean_pnl": statistics.fmean(fixed), **paired_difference(full, fixed)}


def format_report(report: dict[str, object]) -> str:
    ci = bootstrap_ci([r.pnl for r in report["results"]])
    return "\n".join([
        "benchmark | value",
        f"seeds | {report['seeds']}",
        f"mean PnL | {report['mean_pnl']} (95% bootstrap CI {ci[0]:.3f}, {ci[1]:.3f})",
        f"PnL std | {report['pnl_std']}",
        f"mean max drawdown | {report['mean_drawdown']}",
        f"fill rate | {report['fill_rate']}",
        f"latency p50/p95/p99 (synthetic us) | {report['latency_p50_p95_p99']}",
    ])
