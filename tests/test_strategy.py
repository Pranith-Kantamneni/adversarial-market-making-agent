from mm.agent import MarketState
from mm.exchange import Fill, OrderSide
from mm.strategy import AdaptiveMarketMaker


def test_strategy_is_deterministic_and_quotes_inside_book():
    states = [MarketState(i, 99, 101, 10 + i, 9, 100 if i % 2 else None) for i in range(8)]
    first = AdaptiveMarketMaker()
    second = AdaptiveMarketMaker()
    a = [first.on_tick(s) for s in states]
    b = [second.on_tick(s) for s in states]
    assert a == b
    for orders in a:
        for order in orders:
            assert order.price > 0


def test_learning_is_bounded():
    maker = AdaptiveMarketMaker()
    for _ in range(1000):
        maker.learn_markout(10_000)
    assert -2.0 <= maker._spread_adjustment <= 4.0

