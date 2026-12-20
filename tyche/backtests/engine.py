"""Long-only backtest (YES, or NO via side="no") with next-observation execution."""
from collections.abc import Callable, Sequence
from ..data import Observation

Signal = Callable[[Sequence[Observation]], int]

def backtest(rows: Sequence[Observation], signal: Signal, fee_per_share: float = 0.0,
             side: str = "yes", settle: bool = False) -> float:
    """Return hypothetical USD PnL per share; ignores slippage and partial fills.

    side="no" trades the NO token (ask=1-bid, bid=1-ask) on the same YES-derived
    signal, i.e. the inverse of the strategy. settle=True pays a position still
    open at the end $1 or $0 by whether BTC finished >= where it started
    (approximation of the Chainlink Up/Down rule) instead of selling at the bid.
    """
    if side not in ("yes", "no"):
        raise ValueError("side must be yes or no")
    if fee_per_share < 0:
        raise ValueError("Fee must be nonnegative")
    if any(a.timestamp_ms >= b.timestamp_ms for a, b in zip(rows, rows[1:])):
        raise ValueError("Observations must be strictly time-ordered")
    buy = (lambda r: r.ask) if side == "yes" else (lambda r: 1 - r.bid)
    sell = (lambda r: r.bid) if side == "yes" else (lambda r: 1 - r.ask)
    cash = 0.0
    held = False
    for index in range(1, len(rows)):
        desired = signal(rows[:index])
        if desired not in (-1, 0, 1):
            raise ValueError("Signal must be -1, 0 or 1")
        current = rows[index]
        if desired == 1 and not held:
            cash -= buy(current) + fee_per_share
            held = True
        elif desired == -1 and held:
            cash += sell(current) - fee_per_share
            held = False
    if held:
        if settle:
            up = rows[-1].btc_price >= rows[0].btc_price
            cash += (1.0 if up == (side == "yes") else 0.0) - fee_per_share
        else:
            cash += sell(rows[-1]) - fee_per_share
    return cash
