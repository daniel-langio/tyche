"""Simple long-only YES backtest with next-observation execution.

A signal generated at observation t is executed at t+1, avoiding same-bar
look-ahead. Cash/PnL are denominated in hypothetical USD per share.
"""
from collections.abc import Callable, Sequence
from .data import Observation

Signal = Callable[[Sequence[Observation]], int]


def backtest(rows: Sequence[Observation], signal: Signal, fee_per_share: float = 0.0) -> float:
    """Return terminal marked-to-bid profit for one share, starting flat.

    This deliberately ignores partial fills, slippage, market settlement,
    financing and execution delays beyond one observation.
    """
    if fee_per_share < 0:
        raise ValueError("Fee must be nonnegative")
    if any(a.timestamp_ms >= b.timestamp_ms for a, b in zip(rows, rows[1:])):
        raise ValueError("Observations must be strictly time-ordered")
    cash = 0.0
    held = False
    for index in range(1, len(rows)):
        desired = signal(rows[:index])
        if desired not in (-1, 0, 1):
            raise ValueError("Signal must be -1, 0 or 1")
        current = rows[index]
        if desired == 1 and not held:
            cash -= current.ask + fee_per_share
            held = True
        elif desired == -1 and held:
            cash += current.bid - fee_per_share
            held = False
    if held:
        cash += rows[-1].bid - fee_per_share
    return cash
