"""Mixed strategy: follow whichever base strategy (or its inverse) won in the current situation.

A situation is (phase of the 5-minute market, YES price level), computed from past
rows only. fit() finds, per situation, the arm with the best mean PnL per trade on
training markets; run_mixed() then trades only those arms and stays flat elsewhere.
Always evaluate on markets that were not used in fit().
"""
from collections import defaultdict
from .engine import backtest
from .run_day import STRATEGIES

ARMS = [(k, side) for k in STRATEGIES for side in ("yes", "no")]  # "no" = inverse

def _signal(name):
    return STRATEGIES[name]() if name == "trend_following" else STRATEGIES[name]

def bucket(rows, i):
    """Situation at decision tick i, using rows[:i] only."""
    last = rows[i - 1]
    seconds = (last.timestamp_ms - rows[0].timestamp_ms) / 1000
    phase = "early" if seconds < 100 else "mid" if seconds < 200 else "late"
    mid = (last.bid + last.ask) / 2
    return phase, "low" if mid < 0.35 else "high" if mid > 0.65 else "even"

def fit(markets, min_trades: int = 8):
    """markets: list of row lists. Returns (policy {bucket: arm}, stats {bucket: {arm: (n, mean)}})."""
    acc = defaultdict(lambda: defaultdict(lambda: [0, 0.0]))
    for rows in markets:
        for name, side in ARMS:
            log = []
            backtest(rows, _signal(name), side=side, log=log)
            for entry, _, pnl in log:
                cell = acc[bucket(rows, entry)][(name, side)]
                cell[0] += 1
                cell[1] += pnl
    stats = {b: {a: (n, s / n) for a, (n, s) in arms.items()} for b, arms in acc.items()}
    policy = {}
    for b, arms in stats.items():
        eligible = {a: m for a, (n, m) in arms.items() if n >= min_trades and m > 0}
        if eligible:
            policy[b] = max(eligible, key=eligible.get)
    return policy, stats

def run_mixed(rows, policy, settle: bool = False, log: list | None = None) -> float:
    """PnL per share of the mixed strategy on one market (same fills as engine.backtest).

    log, if given, receives the entry index of every trade (empty list = market not played).
    """
    sigs = {name: _signal(name) for name in STRATEGIES}
    cash, pos = 0.0, None  # pos = (name, side, cost)
    prices = {"yes": (lambda r: r.ask, lambda r: r.bid), "no": (lambda r: 1 - r.bid, lambda r: 1 - r.ask)}
    for i in range(1, len(rows)):
        d = {name: sig(rows[:i]) for name, sig in sigs.items()}
        if pos is None:
            arm = policy.get(bucket(rows, i))
            if arm and d[arm[0]] == 1:
                cost = prices[arm[1]][0](rows[i])
                cash -= cost
                pos = (arm[0], arm[1], cost)
                if log is not None:
                    log.append(i)
        elif d[pos[0]] == -1:
            cash += prices[pos[1]][1](rows[i])
            pos = None
    if pos is not None:
        if settle:
            up = rows[-1].btc_price >= rows[0].btc_price
            cash += 1.0 if up == (pos[1] == "yes") else 0.0
        else:
            cash += prices[pos[1]][1](rows[-1])
    return cash
