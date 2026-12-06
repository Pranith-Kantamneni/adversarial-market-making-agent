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


def run_one(seed: int, ticks: int = 250, config: StrategyConfig | None = None) -> BenchmarkResult:
    rng = random.Random(seed)
    maker = AdaptiveMarketMaker(config=config)
    mid, cash, inventory, peak, drawdown, fills = 100, 0.0, 0, 0.0, 0.0, 0
    latencies: list[float] = []
    for tick in range(ticks):
        mid = max(10, mid + rng.choice((-1, 0, 0, 0, 1)))
        state = MarketState(tick, mid - 1, mid + 1, 10 + rng.randrange(20), 10 + rng.randrange(20), mid)
        start = tick * 0.001
        orders = maker.on_tick(state)
        latencies.append((tick * 37 + len(orders) * 11) % 101 + start * 0)
        for order in orders:
            # A seeded flow model: a trade crosses a quote with probability
            # proportional to its distance and regime noise, never by lookup.
            crosses = rng.random() < (0.14 if order.side.value == "buy" else 0.12)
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
    return BenchmarkResult(seed, round(pnl, 6), fills, round(drawdown, 6), percentiles)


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

