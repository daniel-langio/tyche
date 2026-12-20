"""Long-only backtest (YES, or NO via side="no") with next-observation execution."""
from collections.abc import Callable, Sequence
from ..data import Observation

Signal = Callable[[Sequence[Observation]], int]

def backtest(rows: Sequence[Observation], signal: Signal, fee_per_share: float = 0.0,
             side: str = "yes", settle: bool = False, log: list | None = None) -> float:
    """Return hypothetical USD PnL per share; ignores slippage and partial fills.

    side="no" trades the NO token (ask=1-bid, bid=1-ask) on the same YES-derived
    signal, i.e. the inverse of the strategy. settle=True pays a position still
    open at the end $1 or $0 by whether BTC finished >= where it started
    (approximation of the Chainlink Up/Down rule) instead of selling at the bid.
    log, if given, receives one (entry_index, exit_index, pnl) per round trip.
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
    entry = None  # (index, cost) while a position is open
    for index in range(1, len(rows)):
        desired = signal(rows[:index])
        if desired not in (-1, 0, 1):
            raise ValueError("Signal must be -1, 0 or 1")
        current = rows[index]
        if desired == 1 and entry is None:
            cost = buy(current) + fee_per_share
            cash -= cost
            entry = (index, cost)
        elif desired == -1 and entry is not None:
            proceeds = sell(current) - fee_per_share
            cash += proceeds
            if log is not None:
                log.append((entry[0], index, proceeds - entry[1]))
            entry = None
    if entry is not None:
        if settle:
            up = rows[-1].btc_price >= rows[0].btc_price
            proceeds = (1.0 if up == (side == "yes") else 0.0) - fee_per_share
        else:
            proceeds = sell(rows[-1]) - fee_per_share
        cash += proceeds
        if log is not None:
            log.append((entry[0], len(rows) - 1, proceeds - entry[1]))
    return cash
