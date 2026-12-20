from tyche.backtests.engine import backtest
from tyche.backtests.run_day import STRATEGIES, make_signal, sides
from tyche.data.observations import Observation
from tyche.strategies.edge import EdgeMomentum, FairValue, FairValueNo, Features, LateLockIn, VolBreakout

def market(btc, mid, seconds=300, half=0.01):
    """One observation per second; btc(s) and mid(s) are functions of elapsed seconds."""
    return [Observation(s * 1000, btc(s), mid(s), mid(s) - half, mid(s) + half) for s in range(seconds)]

def wiggle(s):  # +-1 noise around 100
    return 100 + (1 if s % 2 else -1)

def rising(s):  # noise, then a steady climb that leaves BTC far above its start
    return wiggle(s) + (0 if s < 100 else (s - 100) * 0.5)

def test_implied_up_high_after_big_gap_low_after_drop():
    up = Features().update(market(rising, lambda s: 0.5, 200))
    down = Features().update(market(lambda s: wiggle(s) - (0 if s < 100 else (s - 100) * 0.5), lambda s: 0.5, 200))
    assert up["implied"] > 0.95 and down["implied"] < 0.05

def test_fair_value_buys_cheap_yes_and_settles_up():
    rows = market(rising, lambda s: 0.5)
    pnl = backtest(rows, FairValue(), settle=True)
    assert 0.4 < pnl < 0.5  # paid ~0.51, collected $1

def test_fair_value_no_buys_cheap_no_when_btc_falls():
    falling = lambda s: wiggle(s) - (0 if s < 100 else (s - 100) * 0.2)
    rows = market(falling, lambda s: 0.5)
    assert backtest(rows, FairValueNo(), side="no", settle=True) > 0.4
    assert backtest(rows, FairValue(), settle=True) == 0  # no YES edge, never trades

def test_late_lockin_waits_for_last_minute():
    log = []
    backtest(market(rising, lambda s: 0.8), LateLockIn(), settle=True, log=log)
    assert log and log[0][0] >= 240  # entry index only inside the final 60s

def test_edge_gate_blocks_expensive_yes_but_not_cheap():
    creeping = lambda s: wiggle(s) + (0 if s < 100 else (s - 100) * 0.05)  # implied Up ~0.6
    cheap, dear = market(creeping, lambda s: 0.5), market(creeping, lambda s: 0.97)
    log_cheap, log_dear = [], []
    backtest(cheap, EdgeMomentum(), log=log_cheap)
    backtest(dear, EdgeMomentum(), log=log_dear)
    assert log_cheap and len(log_dear) < len(log_cheap) / 10  # dear only trades once the gap makes YES near-certain

def test_vol_breakout_only_after_outsized_move():
    jump = lambda s: wiggle(s) + (0 if s < 150 else 30)
    sig, out = VolBreakout(), []
    rows = market(jump, lambda s: 0.5, 160)
    for i in range(1, len(rows) + 1):
        out.append(sig(rows[:i]))
    assert out[100] == 0 and out[-1] == 1

def test_registry_and_sides():
    assert sides("fair_value_no") == ("no",) and sides("momentum") == ("yes", "no")
    for name in STRATEGIES:
        assert callable(make_signal(name))
