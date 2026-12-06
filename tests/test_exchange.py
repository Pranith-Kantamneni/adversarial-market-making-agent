import pytest

try:
    from hypothesis import given, strategies as st
except ModuleNotFoundError:  # Keep the smoke suite runnable in minimal CI images.
    given = None
    st = None

from mm.exchange import LimitOrderBook, Order, OrderSide


def _assert_uncrossed(stream):
    book = LimitOrderBook()
    for i, (price, qty) in enumerate(stream):
        side = OrderSide.BUY if i % 2 == 0 else OrderSide.SELL
        book.submit(Order(i + 1, "t", side, price, qty, i))
        book.assert_uncrossed()


if given is not None:
    @given(st.lists(st.tuples(st.integers(1, 20), st.integers(1, 5)), max_size=30))
    def test_book_never_crosses_after_valid_submissions(stream):
        _assert_uncrossed(stream)
else:
    def test_book_never_crosses_after_valid_submissions():
        _assert_uncrossed([(p, q) for p, q in [(1, 1), (20, 2), (10, 3), (2, 1)]])


def test_partial_fill_and_cancel_are_conservative():
    book = LimitOrderBook()
    book.submit(Order(1, "maker", OrderSide.SELL, 101, 5, 0))
    fills = book.submit(Order(2, "taker", OrderSide.BUY, 102, 2, 1))
    assert [(f.price, f.quantity) for f in fills] == [(101, 2)]
    assert book.cancel(1) == 3
    assert book.snapshot() == {"bids": (), "asks": ()}


def test_invalid_and_duplicate_orders_rejected():
    book = LimitOrderBook()
    order = Order(1, "x", OrderSide.BUY, 100, 1, 0)
    book.submit(order)
    with pytest.raises(ValueError):
        book.submit(order)
    with pytest.raises(ValueError):
        book.submit(Order(3, "x", OrderSide.BUY, 0, 1, 0))
