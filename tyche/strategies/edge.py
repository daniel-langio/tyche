"""Strategies built on the BTC gap to the window start (implied Up probability).

A 5-minute market resolves Up if BTC ends >= its start. With gap = btc_now - btc_open,
BTC volatility sigma (per sqrt-second, last 60s) and `left` seconds remaining,
implied_up = Phi(gap / (sigma * sqrt(left))). Edge = implied_up - price paid.
Time counts from the first observation; no drift, no fees. All decisions use past rows only.
"""
from collections import deque
from collections.abc import Sequence
from math import erf, sqrt
from ..data import Observation
from .mean_reversion import mean_reversion
from .momentum import momentum
from .trend_following import TrendFollowing


class Features:
    """Incremental tracker: call update(rows) with a growing prefix of one market."""

    def __init__(self, window: float = 60.0, length: float = 300.0) -> None:
        self.window, self.length = window, length
        self.n, self.t0, self.open, self.last, self.t = 0, None, None, None, 0.0
        self.hist: deque = deque()  # (t, price, squared change) at each BTC change in window
        self.sq = 0.0
        self.flips, self.sign = 0, 0        # times the BTC gap changed sign
        self.mids: deque = deque()          # (t, midpoint) of recent rows, ~15s

    def update(self, rows: Sequence[Observation]) -> dict | None:
        if len(rows) < self.n:
            self.__init__(self.window, self.length)
        for r in rows[self.n:]:
            if self.t0 is None:
                self.t0, self.open = r.timestamp_ms, r.btc_price
            self.t = (r.timestamp_ms - self.t0) / 1000
            if r.btc_price != self.last:
                d2 = 0.0 if self.last is None else (r.btc_price - self.last) ** 2
                self.sq += d2
                self.hist.append((self.t, r.btc_price, d2))
                self.last = r.btc_price
                gap = r.btc_price - self.open
                sign = (gap > 0) - (gap < 0)
                if sign and self.sign and sign != self.sign:
                    self.flips += 1
                self.sign = sign or self.sign
            self.mids.append((self.t, (r.bid + r.ask) / 2))
            while len(self.mids) > 1 and self.mids[1][0] <= self.t - 15:
                self.mids.popleft()
            while self.hist and self.hist[0][0] < self.t - self.window:
                self.sq -= self.hist.popleft()[2]
        self.n = len(rows)
        if not rows:
            return None
        r, span = rows[-1], min(self.window, self.t)
        sigma = sqrt(max(self.sq, 0.0) / span) if span > 0 else 0.0
        left = max(self.length - self.t, 1.0)
        implied = None
        if sigma > 0:
            implied = 0.5 * (1 + erf((r.btc_price - self.open) / (sigma * sqrt(left)) / sqrt(2)))
        ref = next((m for t, m in reversed(self.mids) if t <= self.t - 10), self.mids[0][1])
        return {"elapsed": self.t, "left": left, "sigma": sigma, "implied": implied,
                "bid": r.bid, "ask": r.ask, "spread": r.ask - r.bid,
                "gap": r.btc_price - self.open, "flips": self.flips,
                "mid_chg_10": (r.bid + r.ask) / 2 - ref}

    def extreme_since(self, seconds: float, low: bool = True) -> float | None:
        """Lowest (or highest) BTC price seen in the last `seconds` (within the tracked window)."""
        prices = [p for t, p, _ in self.hist if t >= self.t - seconds]
        return (min(prices) if low else max(prices)) if prices else None

    def price_ago(self, seconds: float) -> float | None:
        for t, price, _ in reversed(self.hist):
            if t <= self.t - seconds:
                return price
        return None


class _HoldToEnd:
    """Enter once when want() says so, then hold (the engine closes or settles at the end)."""
    min_elapsed = 15

    def __init__(self, direction: int = 1) -> None:
        self.direction, self.features, self.entered = direction, Features(), False

    def __call__(self, rows: Sequence[Observation]) -> int:
        if not rows:
            return 0
        x = self.features.update(rows)
        if self.entered:
            return 1
        if x and x["implied"] is not None and x["elapsed"] >= self.min_elapsed and self.want(x):
            self.entered = True
            return 1
        return 0


class FairValue(_HoldToEnd):
    """Buy the side whose fair value (implied probability) beats its price by `threshold`.

    direction=1 trades YES (run with side="yes"); direction=-1 trades NO (side="no").
    """

    def __init__(self, direction: int = 1, threshold: float = 0.08, max_spread: float = 0.06) -> None:
        super().__init__(direction)
        self.threshold, self.max_spread = threshold, max_spread

    def want(self, x: dict) -> bool:
        edge = x["implied"] - x["ask"] if self.direction == 1 else x["bid"] - x["implied"]
        return edge > self.threshold and x["spread"] <= self.max_spread


class LateLockIn(_HoldToEnd):
    """In the last `secs_left` seconds, buy the side the BTC gap makes ~certain to win."""

    def __init__(self, direction: int = 1, secs_left: float = 60, certainty: float = 0.92,
                 max_price: float = 0.97) -> None:
        super().__init__(direction)
        self.secs_left, self.certainty, self.max_price = secs_left, certainty, max_price

    def want(self, x: dict) -> bool:
        if x["left"] > self.secs_left:
            return False
        if self.direction == 1:
            return x["implied"] >= self.certainty and x["ask"] <= self.max_price
        return x["implied"] <= 1 - self.certainty and x["bid"] >= 1 - self.max_price


class FairValueV2(FairValue):
    """fair_value plus the filters that separated winning from losing trades on recorded data.

    Besides edge > threshold and a tight spread it requires:
      - BTC not choppy: the gap to the start changed sign at most `max_flips` times
        (a gap-based probability is unreliable when BTC keeps crossing its start);
      - early entry: at most `max_elapsed` seconds in (late entries lost on average);
      - the market still lags: its midpoint did NOT move in the gap's direction over the
        last 10 seconds, so the mispricing has not started to close.
    """

    def __init__(self, direction: int = 1, threshold: float = 0.08, max_spread: float = 0.06,
                 max_flips: int = 4, max_elapsed: float = 120, require_lag: bool = True) -> None:
        super().__init__(direction, threshold, max_spread)
        self.max_flips, self.max_elapsed, self.require_lag = max_flips, max_elapsed, require_lag

    def want(self, x: dict) -> bool:
        if not super().want(x) or x["flips"] > self.max_flips or x["elapsed"] > self.max_elapsed:
            return False
        return not self.require_lag or (x["mid_chg_10"] > 0) != (x["gap"] > 0)


class FairValueV3(FairValueV2):
    """fair_value_v2 plus: BTC must already favour our side (model probability >= min_prob).

    Loss analysis of v2 trades on recorded data: trades entered while the BTC gap was against
    our side (a cheap contrarian bet) won 35% of the time, while trades with the model
    probability for our side at 0.58 or more won 74-79% on both days. Uses only the gap, the
    volatility and the time left at the decision tick.
    """

    def __init__(self, direction: int = 1, min_prob: float = 0.58, **kw) -> None:
        super().__init__(direction, **kw)
        self.min_prob = min_prob

    def want(self, x: dict) -> bool:
        side_prob = x["implied"] if self.direction == 1 else 1 - x["implied"]
        return side_prob >= self.min_prob and super().want(x)


class FairValueV3No(FairValueV3):
    def __init__(self, **kw) -> None:
        super().__init__(direction=-1, **kw)


class FairValueV4(FairValueV3):
    """fair_value_v3 with an exit: sell at entry + `take_profit`, or at `exit_secs`, whichever is first.

    v3 holds to settlement. v4 sells at the quote instead (bid for YES, 1 - ask for NO), so its result
    depends on the quote path after entry, which recorded data shows can disagree with the BTC outcome.
    No entry is made at or after `exit_secs`. One entry per market."""

    def __init__(self, direction: int = 1, take_profit: float = 0.20, exit_secs: float = 210, **kw) -> None:
        super().__init__(direction, **kw)
        if take_profit <= 0 or exit_secs <= self.min_elapsed:
            raise ValueError("take_profit must be positive and exit_secs later than the first entry time")
        self.take_profit, self.exit_secs = take_profit, exit_secs
        self.entry: float | None = None
        self.done = False

    def __call__(self, rows: Sequence[Observation]) -> int:
        if not rows or self.done:
            return 0
        x, last = self.features.update(rows), rows[-1]
        buy, sell = (last.ask, last.bid) if self.direction == 1 else (1 - last.bid, 1 - last.ask)
        if self.entry is not None:
            if sell >= self.entry + self.take_profit or x["elapsed"] >= self.exit_secs:
                self.done = True
                return -1
            return 1
        if (x and x["implied"] is not None and self.min_elapsed <= x["elapsed"] < self.exit_secs and self.want(x)):
            self.entry = buy
            return 1
        return 0


class FairValueV4No(FairValueV4):
    def __init__(self, **kw) -> None:
        super().__init__(direction=-1, **kw)


class FairValueV2No(FairValueV2):
    def __init__(self, **kw) -> None:
        super().__init__(direction=-1, **kw)


class FairValueNo(FairValue):
    def __init__(self, **kw) -> None:
        super().__init__(direction=-1, **kw)


class LateLockInNo(LateLockIn):
    def __init__(self, **kw) -> None:
        super().__init__(direction=-1, **kw)


class EdgeGated:
    """Wrap a base signal: enter only when implied_up - ask > min_edge and spread <= max_spread.

    Exits are never blocked. If the base is still long when the gate opens, it enters then.
    """

    def __init__(self, base, min_edge: float = 0.0, max_spread: float = 0.05, min_elapsed: float = 15) -> None:
        self.base, self.min_edge, self.max_spread, self.min_elapsed = base, min_edge, max_spread, min_elapsed
        self.features, self.held = Features(), False

    def __call__(self, rows: Sequence[Observation]) -> int:
        if not rows:
            return 0
        desired, x = self.base(rows), self.features.update(rows)
        if self.held:
            self.held = desired != -1
            return desired
        gate = (x and x["implied"] is not None and x["elapsed"] >= self.min_elapsed
                and x["implied"] - x["ask"] > self.min_edge and x["spread"] <= self.max_spread)
        if desired == 1 and gate:
            self.held = True
            return 1
        return 0


class EdgeMomentum(EdgeGated):
    def __init__(self) -> None:
        super().__init__(momentum)


class EdgeMeanReversion(EdgeGated):
    def __init__(self) -> None:
        super().__init__(mean_reversion)


class EdgeTrendFollowing(EdgeGated):
    def __init__(self) -> None:
        super().__init__(TrendFollowing())


class VolBreakout:
    """Follow BTC only when its move over `lookback` seconds exceeds k standard deviations."""

    def __init__(self, lookback: float = 10, k: float = 1.5, min_elapsed: float = 20) -> None:
        self.lookback, self.k, self.min_elapsed, self.features = lookback, k, min_elapsed, Features()

    def __call__(self, rows: Sequence[Observation]) -> int:
        if not rows:
            return 0
        x = self.features.update(rows)
        past = self.features.price_ago(self.lookback)
        if not x or x["sigma"] <= 0 or past is None or x["elapsed"] < self.min_elapsed:
            return 0
        z = (rows[-1].btc_price - past) / (x["sigma"] * sqrt(self.lookback))
        return (z > self.k) - (z < -self.k)


class CheapReversal:
    """Buy a cheap token when BTC bounces off a recent extreme, keep it for a big multiple.

    Adapted from a video method (cheap shares near 21c bought on a reversal, redeemed near
    $1) to 5-minute markets. Buy once when all hold, for the traded token:
      - its ask is at most `cheap`;
      - cushion: BTC-implied probability of that side beats the ask by `min_edge`;
      - bounce: BTC moved at least `bounce` standard deviations off its low (Up side) or
        high (Down side) of the last `bounce_secs`, and is still moving that way over 5s;
      - at least `min_elapsed` seconds in and a spread of `max_spread` or less.
    Sell when the bid reaches `target_mult` times the entry price (capped at 0.99);
    otherwise hold to settlement. direction=1 trades YES, -1 trades NO.
    """

    def __init__(self, direction: int = 1, cheap: float = 0.25, min_edge: float = 0.10,
                 bounce_secs: float = 30, bounce: float = 1.0, target_mult: float = 3.0,
                 min_elapsed: float = 15, max_spread: float = 0.06) -> None:
        if direction not in (1, -1) or not 0 < cheap < 1 or target_mult <= 1 or bounce_secs > 60:
            raise ValueError("Invalid direction, cheap, target_mult or bounce_secs")
        self.direction, self.cheap, self.min_edge = direction, cheap, min_edge
        self.bounce_secs, self.bounce, self.target_mult = bounce_secs, bounce, target_mult
        self.min_elapsed, self.max_spread = min_elapsed, max_spread
        self.features, self.entry, self.done = Features(), None, False

    def __call__(self, rows: Sequence[Observation]) -> int:
        if not rows or self.done:
            return 0
        x, last = self.features.update(rows), rows[-1]
        buy, sell = (last.ask, last.bid) if self.direction == 1 else (1 - last.bid, 1 - last.ask)
        if self.entry is not None:
            if sell >= min(self.entry * self.target_mult, 0.99):
                self.done = True
                return -1
            return 1
        if not x or x["implied"] is None or x["elapsed"] < self.min_elapsed or x["spread"] > self.max_spread:
            return 0
        fair = x["implied"] if self.direction == 1 else 1 - x["implied"]
        extreme = self.features.extreme_since(self.bounce_secs, low=self.direction == 1)
        recent = self.features.price_ago(5)
        if buy > self.cheap or fair - buy < self.min_edge or extreme is None or recent is None or x["sigma"] <= 0:
            return 0
        move = (last.btc_price - extreme) if self.direction == 1 else (extreme - last.btc_price)
        turning = last.btc_price > recent if self.direction == 1 else last.btc_price < recent
        if turning and move / (x["sigma"] * self.bounce_secs ** 0.5) >= self.bounce:
            self.entry = buy
            return 1
        return 0


class CheapReversalNo(CheapReversal):
    def __init__(self, **kw) -> None:
        super().__init__(direction=-1, **kw)
