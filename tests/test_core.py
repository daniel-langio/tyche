from tyche.data import Observation
from tyche.strategies import momentum, mean_reversion, probability_edge, order_book_imbalance
from tyche.backtests import backtest


def row(t, btc, bid=0.4, ask=0.5):
    return Observation(t, btc, (bid + ask) / 2, bid, ask)


def test_signals():
    rows = [row(1, 100), row(2, 110), row(3, 120)]
    assert momentum(rows, 2) == 1
    assert mean_reversion(rows, 3) == -1
    assert probability_edge(rows[-1], 0.8) == 1
    assert order_book_imbalance(9, 1) == 1


def test_next_bar_execution_and_spread():
    rows = [row(1, 100), row(2, 101), row(3, 102)]
    assert abs(backtest(rows, lambda history: 1) - (-0.1)) < 1e-9


def test_no_trade():
    assert backtest([row(1, 100), row(2, 101)], lambda history: 0) == 0
