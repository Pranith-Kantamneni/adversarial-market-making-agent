from mm.exchange import Order, OrderSide
from mm.risk import RiskConfig, RiskGate


def test_inventory_and_fat_finger_caps():
    gate = RiskGate(RiskConfig(max_inventory=3, max_order_size=10, price_band_ticks=5))
    buy = gate.approve(Order(1, "mm", OrderSide.BUY, 102, 10, 0), 100)
    assert buy is not None and buy.quantity == 3
    far = gate.approve(Order(2, "mm", OrderSide.BUY, 200, 1, 0), 100)
    assert far is None


def test_rate_limit_and_kill_switch():
    gate = RiskGate(RiskConfig(max_messages_per_tick=1, max_drawdown=1))
    assert gate.approve(Order(1, "mm", OrderSide.BUY, 100, 1, 0), 100) is not None
    assert gate.approve(Order(2, "mm", OrderSide.BUY, 100, 1, 0), 100) is None
    gate.mark_to_market(100)
    gate.state.cash = -10
    gate.mark_to_market(100)
    gate.begin_tick()
    assert gate.approve(Order(3, "mm", OrderSide.BUY, 100, 1, 1), 100) is None

