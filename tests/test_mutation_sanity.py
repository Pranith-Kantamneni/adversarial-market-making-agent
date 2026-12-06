"""Mutation sanity: these assertions must fail if two guards are removed."""

import pytest

from mm.exchange import LimitOrderBook, Order, OrderSide
from mm.risk import RiskConfig, RiskGate


def test_mutant_crossed_book_is_detected():
    book = LimitOrderBook()
    # This simulates a mutant that inserts without matching.
    book._bids[101].append(type("Resting", (), {"remaining": 1})())
    book._asks[100].append(type("Resting", (), {"remaining": 1})())
    with pytest.raises(AssertionError):
        book.assert_uncrossed()


def test_mutant_inventory_bypass_is_detected():
    gate = RiskGate(RiskConfig(max_inventory=2, max_order_size=10))
    approved = gate.approve(Order(1, "x", OrderSide.BUY, 100, 10, 0), 100)
    assert approved is not None
    assert approved.quantity <= gate.config.max_inventory

