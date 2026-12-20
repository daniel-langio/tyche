"""Tests for the early trend-following strategy."""
from tyche.data import Observation
from tyche.strategies.trend_following import TrendFollowing, trend_following


def row(t, midpoint):
    return Observation(t, 100, midpoint, midpoint - 0.01, midpoint + 0.01)


def test_detect_early_trend():
    rows = [row(1, .40), row(2, .41), row(3, .42), row(4, .44)]
    assert trend_following(rows, lookback=3) == 1


def test_avoid_late_entry():
    rows = [row(1, .40), row(2, .44), row(3, .48), row(4, .53)]
    assert trend_following(rows, lookback=3) == 0


def test_exit_on_weakness():
    rows = [row(1, .40), row(2, .41), row(3, .42), row(4, .44), row(5, .42)]
    strategy = TrendFollowing(lookback=3)
    assert strategy(rows[:4]) == 1
    assert strategy(rows) == -1


def test_exit_on_take_profit():
    rows = [row(1, .40), row(2, .41), row(3, .42), row(4, .44), row(5, .55)]
    strategy = TrendFollowing(lookback=3)
    assert strategy(rows[:4]) == 1
    assert strategy(rows) == -1


def test_invalid_parameters():
    import pytest
    with pytest.raises(ValueError):
        TrendFollowing(lookback=0)
