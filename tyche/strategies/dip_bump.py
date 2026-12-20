"""Dip-bump: buy a market's dip once, sell on the first bump, then sit out the market.

Buy rule (all must hold, evaluated on the traded token's ask):
  1. at least `min_elapsed` seconds in and before `exit_secs`;
  2. spread <= `max_spread`;
  3. the ask is at least `drop` below the token's opening price (mid of the first row);
  4. entry timing, by `mode`:
     "low"  - the ask is the lowest seen so far (buy at the low);
     "turn" - the reversal is in flight: the market already dipped `drop` below the open,
              the ask is at least `confirm` above that low, it rose over the last
              `slope_secs`, and the rise from the low is still smaller than `bump`
              (the bump is ahead, not already spent).
Sell rule: the bid reaches entry ask + `bump` (first bump), or `exit_secs` (default 3:00)
is reached, whichever comes first. At most one round trip per market.
Decisions use past rows only; the backtester executes at the following observation.
"""
from collections.abc import Sequence
from ..data import Observation


class DipBump:
    """direction=1 trades YES (run with side="yes"); direction=-1 trades NO (side="no")."""

    def __init__(self, direction: int = 1, drop: float = 0.10, bump: float = 0.05,
                 min_elapsed: float = 10, max_spread: float = 0.06, exit_secs: float = 180,
                 mode: str = "low", confirm: float = 0.01, slope_secs: float = 5) -> None:
        if direction not in (1, -1) or drop <= 0 or bump <= 0 or not min_elapsed < exit_secs:
            raise ValueError("Invalid direction, drop, bump or times")
        if mode not in ("low", "turn") or confirm < 0 or slope_secs <= 0:
            raise ValueError("Invalid mode, confirm or slope_secs")
        self.mode, self.confirm, self.slope_secs = mode, confirm, slope_secs
        self.history: list = []  # (seconds, buy price) of every row seen
        self.direction, self.drop, self.bump = direction, drop, bump
        self.min_elapsed, self.max_spread, self.exit_secs = min_elapsed, max_spread, exit_secs
        self.opening: float | None = None  # traded token's mid on the first row
        self.lowest: float | None = None   # lowest buy price seen so far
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
        if self.opening is None:
            self.opening = (buy + sell) / 2
        self.lowest = buy if self.lowest is None else min(self.lowest, buy)
        elapsed = (last.timestamp_ms - rows[0].timestamp_ms) / 1000
        self.history.append((elapsed, buy))
        if self.entry is not None:
            if sell >= self.entry + self.bump or elapsed >= self.exit_secs:
                self.done = True
                return -1
            return 1
        if (self.min_elapsed <= elapsed < self.exit_secs and last.ask - last.bid <= self.max_spread
                and self._timing(buy, elapsed)):
            self.entry = buy
            return 1
        return 0

    def _timing(self, buy: float, elapsed: float) -> bool:
        if self.mode == "low":
            return buy <= self.opening - self.drop and buy <= self.lowest
        if self.lowest > self.opening - self.drop:  # no real dip yet
            return False
        ago = next((p for t, p in reversed(self.history) if t <= elapsed - self.slope_secs), None)
        return (ago is not None and buy > ago and buy >= self.lowest + self.confirm
                and buy - self.lowest < self.bump)


class DipBumpNo(DipBump):
    def __init__(self, **kw) -> None:
        super().__init__(direction=-1, **kw)


class DipBumpTurn(DipBump):
    def __init__(self, **kw) -> None:
        super().__init__(mode="turn", **kw)


class DipBumpTurnNo(DipBump):
    def __init__(self, **kw) -> None:
        super().__init__(direction=-1, mode="turn", **kw)
