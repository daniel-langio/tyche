"""Dip-bump: buy a market's dip once, sell on the first bump, then sit out the market.

Buy rule (all must hold, evaluated on the traded token's ask):
  1. at least `min_elapsed` seconds in and before `exit_secs`;
  2. spread <= `max_spread`;
  3. the ask is at least `drop` below the token's opening price (mid of the first row);
  4. entry timing, by `mode`:
     "low"  - the ask is the lowest seen so far (buy at the low);
     "turn" - an uptrend is in flight: the market already dipped `drop` below the open,
              the price has been climbing for at least `trend_secs` since its low, at least
              `up_share` of its moves since the low were up (over `min_moves` or more), it is
              `confirm` or more above the low, and that rise is still smaller than `bump`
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
                 mode: str = "low", confirm: float = 0.02, trend_secs: float = 10,
                 up_share: float = 0.6, min_moves: int = 3) -> None:
        if direction not in (1, -1) or drop <= 0 or bump <= 0 or not min_elapsed < exit_secs:
            raise ValueError("Invalid direction, drop, bump or times")
        if mode not in ("low", "turn") or confirm < 0 or trend_secs <= 0 or not 0 < up_share <= 1:
            raise ValueError("Invalid mode, confirm, trend_secs or up_share")
        self.mode, self.confirm, self.trend_secs = mode, confirm, trend_secs
        self.up_share, self.min_moves = up_share, min_moves
        self.low_time = 0.0                    # when the lowest price was last touched
        self.ups = self.downs = 0              # moves since that low
        self.prev: float | None = None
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
        elapsed = (last.timestamp_ms - rows[0].timestamp_ms) / 1000
        if self.lowest is None or buy <= self.lowest:
            self.lowest, self.low_time, self.ups, self.downs = buy, elapsed, 0, 0
        elif self.prev is not None:
            self.ups += buy > self.prev
            self.downs += buy < self.prev
        self.prev = buy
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
        moves = self.ups + self.downs
        return (elapsed - self.low_time >= self.trend_secs and moves >= self.min_moves
                and self.ups / moves >= self.up_share
                and self.confirm <= buy - self.lowest < self.bump)


class DipBumpNo(DipBump):
    def __init__(self, **kw) -> None:
        super().__init__(direction=-1, **kw)


class DipBumpTurn(DipBump):
    def __init__(self, **kw) -> None:
        super().__init__(mode="turn", **kw)


class DipBumpTurnNo(DipBump):
    def __init__(self, **kw) -> None:
        super().__init__(direction=-1, mode="turn", **kw)
