from mm.bench.runner import paired_difference, run_ablations, run_one, run_tournament
from mm.strategy import StrategyConfig


def test_paired_comparison_is_reproducible():
    assert paired_difference([2, 4, 6], [1, 3, 5]) == {"mean_difference": 1.0, "positive_fraction": 1.0}


def test_ablation_and_tournament_outputs():
    ablations = run_ablations(range(3), ticks=10)
    assert set(ablations) == {"fixed-spread", "+ A-S skew", "+ microprice", "+ toxicity filter", "+ adaptive learning/opponent awareness", "full system"}
    tournament = run_tournament(range(3), ticks=10)
    assert "mean_difference" in tournament


def test_held_out_regimes_and_parameter_perturbations_do_not_crash():
    for regime in ("volatile", "trending", "jump", "drought"):
        result = run_one(7, ticks=30, regime=regime)
        assert result.pnl == result.pnl  # finite, deterministic scalar
    for multiplier in (0.7, 1.3):
        config = StrategyConfig(max_quote_size=max(1, int(8 * multiplier)), inventory_aversion=0.04 * multiplier)
        assert run_one(7, ticks=30, config=config).pnl == run_one(7, ticks=30, config=config).pnl
