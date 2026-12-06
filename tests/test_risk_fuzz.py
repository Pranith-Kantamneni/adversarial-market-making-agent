import random

from mm.exchange import Order, OrderSide
from mm.risk import RiskConfig, RiskGate


def test_risk_limits_hold_across_seeded_adversarial_orders():
    for seed in range(100):
        rng = random.Random(seed)
        gate = RiskGate(RiskConfig(max_inventory=10, max_order_size=3, max_notional=500))
        for tick in range(20):
            gate.begin_tick()
            for ident in range(20):
                side = OrderSide.BUY if rng.randrange(2) else OrderSide.SELL
                order = Order(seed * 10_000 + tick * 100 + ident + 1, "adv", side, rng.randrange(1, 1000), rng.randrange(1, 100), tick)
                approved = gate.approve(order, 100)
                if approved:
                    assert approved.quantity <= 3
                    assert abs(approved.price - 100) <= 500
                    assert approved.price * approved.quantity <= 500
            assert gate.state.messages_this_tick <= 10

