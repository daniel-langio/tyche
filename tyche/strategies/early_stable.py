"""Early-stable entry: buy YES near 49c after a calm opening, sell at +10c or by 1:30.

Time is measured from the first observation. All decisions use past rows only;
the backtester executes at the following observation.
"""
from collections.abc import Sequence
from ..data import Observation


class EarlyStable:
    """Stateful: one entry per market, so make a new instance per backtest.

    1. Watch the first `stable_secs`; if the midpoint range exceeds `stable_range`
       the market is skipped.
    2. Between `stable_secs` and `exit_secs`, buy when the ask is within
       `tolerance` of `entry_price`.
    3. Sell when the bid reaches entry ask + `take_profit`, or at `exit_secs`
       regardless (the time stop).
    """

    def __init__(self, stable_secs: float = 30, stable_range: float = 0.04,
                 entry_price: float = 0.49, tolerance: float = 0.01,
                 take_profit: float = 0.10, exit_secs: float = 90) -> None:
        if not 0 < stable_secs < exit_secs:
            raise ValueError("Need 0 < stable_secs < exit_secs")
        if stable_range < 0 or tolerance < 0 or take_profit <= 0:
            raise ValueError("Invalid ranges or take_profit")
        self.stable_secs, self.stable_range = stable_secs, stable_range
        self.entry_price, self.tolerance = entry_price, tolerance
        self.take_profit, self.exit_secs = take_profit, exit_secs
        self.entry: float | None = None
        self.done = False

    def __call__(self, rows: Sequence[Observation]) -> int:
        if not rows or self.done:
            return 0
        last = rows[-1]
        now = (last.timestamp_ms - rows[0].timestamp_ms) / 1000
        if self.entry is not None:
            if now >= self.exit_secs or last.bid >= self.entry + self.take_profit:
                self.done = True
                return -1
            return 1
        if now < self.stable_secs:
            return 0
        if now >= self.exit_secs:
            self.done = True
            return 0
        opening = [(r.bid + r.ask) / 2 for r in rows
                   if r.timestamp_ms - rows[0].timestamp_ms <= self.stable_secs * 1000]
        if max(opening) - min(opening) > self.stable_range:
            self.done = True  # unstable open: skip this market
            return 0
        if abs(last.ask - self.entry_price) <= self.tolerance + 1e-9:
            self.entry = last.ask
            return 1
        return 0
