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

# --- fair_value_v2 filters -------------------------------------------------
from tyche.strategies.edge import FairValueV2, FairValueV2No

def steady_up(s):  # BTC climbs a steady 0.5 per second: gap > 0, zero sign changes
    return 100 + 0.5 * s

def test_v2_enters_when_the_market_still_lags():
    log = []
    backtest(market(steady_up, lambda s: 0.5), FairValueV2(), settle=True, log=log)
    base_log = []
    backtest(market(steady_up, lambda s: 0.5), FairValue(), settle=True, log=base_log)
    assert log and base_log and log[0][2] > 0.4

def test_v2_skips_when_the_market_is_already_moving_with_btc():
    # mid drifts up with BTC but stays 0.15 under implied: base enters, v2 sees the lag closing
    rows = market(steady_up, lambda s: 0.30 + 0.002 * s)
    base_log, v2_log = [], []
    backtest(rows, FairValue(), log=base_log)
    backtest(rows, FairValueV2(), log=v2_log)
    assert base_log and not v2_log

def test_v2_skips_late_entries():
    rows = market(steady_up, lambda s: 0.99 if s < 150 else 0.5)  # only cheap after 2:30
    base_log, v2_log = [], []
    backtest(rows, FairValue(), log=base_log)
    backtest(rows, FairValueV2(), log=v2_log)
    assert base_log and base_log[0][0] > 120 and not v2_log

def test_v2_skips_a_choppy_btc():
    choppy = lambda s: 100 + 3 * (1 if (s // 8) % 2 == 0 else -1) + 0.02 * s  # crosses its start every 8s
    rows = market(choppy, lambda s: 0.45, 200)
    f = Features()
    assert f.update(rows)["flips"] > 4
    log = []
    backtest(rows, FairValueV2(), log=log)
    assert not log

def test_v2_registered_with_native_sides():
    assert sides("fair_value_v2") == ("yes",) and sides("fair_value_v2_no") == ("no",)

# --- cheap_reversal ---------------------------------------------------------
from tyche.strategies.edge import CheapReversal, CheapReversalNo

def v_shape(s):  # noise, fall to a low around s=60, then a sharp bounce
    base = 100 - (0.4 * s if s < 60 else 0.4 * 60 - 0.9 * (s - 60))
    return wiggle(s) + base

def test_cheap_reversal_waits_for_the_bounce_and_holds_to_settlement():
    rows = market(lambda s: wiggle(s) + 100 - (0.4 * s if s < 60 else 24 - 1.4 * (s - 60)), lambda s: 0.2, 200)
    log = []
    pnl = backtest(rows, CheapReversal(target_mult=10), settle=True, log=log)  # 10x is never reached: held to the end
    assert len(log) == 1 and log[0][0] > 60  # entered after the low, not during the fall
    assert pnl > 0.7  # BTC finished above its start, so the cheap YES share paid $1

def test_cheap_reversal_takes_profit_at_the_multiple():
    # YES ask 0.20 until the bounce, then the quote jumps to 0.70 (3.5x)
    rows = market(lambda s: wiggle(s) + 100 - (0.4 * s if s < 60 else 24 - 1.4 * (s - 60)),
                  lambda s: 0.2 if s < 100 else 0.7, 200)
    log = []
    backtest(rows, CheapReversal(), log=log)
    assert len(log) == 1 and log[0][1] < len(rows) - 1  # sold on the target, not at the end

def test_cheap_reversal_ignores_expensive_tokens_and_falling_markets():
    rows = market(lambda s: wiggle(s) + 100 - (0.4 * s if s < 60 else 24 - 1.4 * (s - 60)), lambda s: 0.6, 200)
    log = []
    backtest(rows, CheapReversal(), log=log)
    assert not log  # ask 0.60 is not cheap
    falling = market(lambda s: wiggle(s) + 100 - 0.4 * s, lambda s: 0.2, 200)
    backtest(falling, CheapReversal(), log=log)
    assert not log  # no bounce, no entry

def test_cheap_reversal_no_mirrors_it_for_the_down_token():
    rows = market(lambda s: wiggle(s) + 100 + (0.4 * s if s < 60 else 24 - 1.4 * (s - 60)), lambda s: 0.8, 200)
    log = []
    backtest(rows, CheapReversalNo(target_mult=10), side="no", settle=True, log=log)
    assert len(log) == 1 and log[0][0] > 60  # NO ask = 1 - bid = 0.21, bought after BTC turned down
    assert sides("cheap_reversal_no") == ("no",)

# --- fair_value_v3 ----------------------------------------------------------
from tyche.strategies.edge import FairValueV3, FairValueV3No

def test_v3_skips_contrarian_entries_that_v2_takes():
    # BTC stays just below its start (implied Up ~0.47, no sign flips) while the YES ask is ~0.22 and drifting up:
    # v2 buys the cheap contrarian side, v3 requires the BTC gap to already favour the side.
    below = lambda s: 100 if s == 0 else 99 + 0.5 * (1 if s % 2 else -1)
    rows = market(below, lambda s: 0.20 + 0.001 * s, 200)
    v2_log, v3_log = [], []
    backtest(rows, FairValueV2(), log=v2_log)
    backtest(rows, FairValueV3(), log=v3_log)
    assert v2_log and not v3_log

def test_v3_still_buys_when_btc_favours_the_side():
    log = []
    backtest(market(steady_up, lambda s: 0.5), FairValueV3(), settle=True, log=log)
    assert log and log[0][2] > 0.4
    down = market(lambda s: 100 - 0.5 * s, lambda s: 0.5 + 0.0008 * s, 200)  # BTC falls, YES quote still drifting up
    nlog = []
    assert backtest(down, FairValueV3No(), side="no", settle=True, log=nlog) > 0.4 and nlog

def test_v3_registered():
    assert sides("fair_value_v3") == ("yes",) and sides("fair_value_v3_no") == ("no",)

# --- fair_value_v4 (v3 entry, take-profit and time stop) ---------------------
from tyche.strategies.edge import FairValueV4, FairValueV4No

def test_v4_sells_at_the_take_profit_not_the_end():
    # enters near 15s at ask ~0.51; the quote jumps to 0.80 at 60s, so bid 0.79 >= 0.51 + 0.20
    rows = market(steady_up, lambda s: 0.5 if s < 60 else 0.8, 240)
    log = []
    pnl = backtest(rows, FairValueV4(), log=log)
    assert len(log) == 1 and log[0][1] < len(rows) - 1 and 0.25 < pnl < 0.3  # sold ~0.79, bought ~0.51

def test_v4_sells_anyway_at_3_30():
    rows = market(steady_up, lambda s: 0.5, 260)  # quote never moves: no take-profit
    log = []
    backtest(rows, FairValueV4(), log=log)
    assert len(log) == 1 and 210 <= log[0][1] <= 211  # exit signal at 3:30, fill on the next row

def test_v4_makes_no_entry_at_or_after_the_time_stop():
    rows = market(steady_up, lambda s: 0.99 if s < 215 else 0.5, 260)  # only cheap after 3:35
    log = []
    backtest(rows, FairValueV4(), log=log)
    assert not log

def test_v4_no_twin_and_registry():
    down = market(lambda s: 100 - 0.3 * s, lambda s: 0.5 + 0.0008 * s if s < 60 else 0.2, 240)
    log = []
    pnl = backtest(down, FairValueV4No(), side="no", log=log)
    assert len(log) == 1 and pnl > 0.2 and log[0][1] < len(down) - 1  # NO price rose with the YES quote falling
    assert sides("fair_value_v4") == ("yes",) and sides("fair_value_v4_no") == ("no",)
