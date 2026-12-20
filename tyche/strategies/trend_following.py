"""Early trend-following strategy for Polymarket YES shares.

Signals: 1 enters/holds, -1 exits, 0 waits. Decisions use only past
observations; the backtester executes at the following observation.
This is a research heuristic, not a prediction of guaranteed profit.
"""
from collections.abc import Sequence
from ..data import Observation


def trend_following(
    rows: Sequence[Observation],
    lookback: int = 3,
    entry_threshold: float = 0.03,
    exit_threshold: float = 0.005,
    take_profit: float = 0.08,
    stop_loss: float = 0.04,
) -> int:
    """Signal an early YES-price upswing and exit on weakness or risk limits.

    Uses the Polymarket midpoint as a proxy for traded YES prices.
    An entry requires a positive lookback move, a rising latest midpoint,
    and a move no greater than twice the entry threshold (avoid chasing).
    This stateless signal cannot know entry price; take-profit and stop-loss
    are applied by :func:`trend_following_signal` below.
    """
    if lookback < 1 or entry_threshold <= 0 or exit_threshold < 0:
        raise ValueError("Invalid trend thresholds or lookback")
    if take_profit <= 0 or stop_loss <= 0:
        raise ValueError("Profit and loss limits must be positive")
    if len(rows) <= lookback:
        return 0
    prices = [(row.bid + row.ask) / 2 for row in rows[-(lookback + 1):]]
    change = prices[-1] - prices[-1 - lookback]
    latest_change = prices[-1] - prices[-2]
    if change >= entry_threshold and change <= 2 * entry_threshold and latest_change > 0:
        return 1
    if latest_change <= -exit_threshold or change < 0:
        return -1
    return 0


class TrendFollowing:
    """Stateful trend strategy for sequential simulation.

    Call once per observation in chronological order. Reset with a new
    instance before each backtest. Exit checks use observed bid against
    the entry ask, making profit/loss limits more conservative.
    """

    def __init__(
        self, lookback: int = 3, entry_threshold: float = 0.03,
        exit_threshold: float = 0.005, take_profit: float = 0.08,
        stop_loss: float = 0.04,
    ) -> None:
        if lookback < 1 or entry_threshold <= 0 or exit_threshold < 0:
            raise ValueError("Invalid trend parameters")
        if take_profit <= 0 or stop_loss <= 0:
            raise ValueError("Profit/loss limits must be positive")
        self.lookback = lookback
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold
        self.take_profit = take_profit
        self.stop_loss = stop_loss
        self.entry_price: float | None = None

    def __call__(self, rows: Sequence[Observation]) -> int:
        """Generate signal from observed history, without future prices.

        Entry price is approximated by the latest ask. For accurate fills,
        a future backtester should pass actual executed fill prices back.
        """
        if not rows:
            return 0
        if self.entry_price is not None:
            bid = rows[-1].bid
            if (bid >= self.entry_price + self.take_profit
                    or bid <= self.entry_price - self.stop_loss):
                self.entry_price = None
                return -1
            if len(rows) >= 2:
                prices = [(r.bid + r.ask) / 2 for r in rows[-2:]]
                if prices[-1] - prices[-2] <= -self.exit_threshold:
                    self.entry_price = None
                    return -1
            return 1
        signal = trend_following(
            rows, self.lookback, self.entry_threshold,
            self.exit_threshold, self.take_profit, self.stop_loss,
        )
        if signal == 1:
            self.entry_price = rows[-1].ask
        return signal if signal == 1 else 0
