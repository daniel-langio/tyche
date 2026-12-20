"""Dip-bump: buy a cheap side once, sell on the first bump, then sit out the market.

At most one round trip per market. Decisions use past rows only; the backtester
executes at the following observation. If no bump comes by `exit_secs` (default 3:00)
the position is sold anyway, and no new entry is made after that time.
"""
from collections.abc import Sequence
from ..data import Observation


class DipBump:
    """direction=1 trades YES (run with side="yes"); direction=-1 trades NO (side="no")."""

    def __init__(self, direction: int = 1, low: float = 0.30, bump: float = 0.05,
                 min_elapsed: float = 10, max_spread: float = 0.06, exit_secs: float = 180) -> None:
        if direction not in (1, -1) or not 0 < low < 1 or bump <= 0 or not min_elapsed < exit_secs:
            raise ValueError("Invalid direction, low, bump or times")
        self.exit_secs = exit_secs
        self.direction, self.low, self.bump = direction, low, bump
        self.min_elapsed, self.max_spread = min_elapsed, max_spread
        self.entry: float | None = None
        self.done = False

    def _prices(self, row: Observation) -> tuple[float, float]:
        """(buy price, sell price) of the traded token."""
        return (row.ask, row.bid) if self.direction == 1 else (1 - row.bid, 1 - row.ask)

    def __call__(self, rows: Sequence[Observation]) -> int:
        if not rows or self.done:
            return 0
        last = rows[-1]
        buy, sell = self._prices(last)
        elapsed = (last.timestamp_ms - rows[0].timestamp_ms) / 1000
        if self.entry is not None:
            if sell >= self.entry + self.bump or elapsed >= self.exit_secs:
                self.done = True
                return -1
            return 1
        if self.min_elapsed <= elapsed < self.exit_secs and buy <= self.low and last.ask - last.bid <= self.max_spread:
            self.entry = buy
            return 1
        return 0


class DipBumpNo(DipBump):
    def __init__(self, **kw) -> None:
        super().__init__(direction=-1, **kw)
