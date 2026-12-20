from tyche.backtests.engine import backtest
from tyche.data.observations import Observation
from tyche.strategies.early_stable import EarlyStable

def obs(sec, mid, half=0.01):
    return Observation(int(sec * 1000), 100.0, mid, mid - half, mid + half)

def test_enters_near_49_and_takes_profit():
    rows = [obs(s, 0.49) for s in range(0, 40)] + [obs(40, 0.50), obs(50, 0.55), obs(60, 0.62), obs(70, 0.62)]
    log = []
    pnl = backtest(rows, EarlyStable(), log=log)
    assert len(log) == 1 and pnl > 0.05  # bought ~0.50, sold at a bid of 0.61

def test_time_stop_at_90s():
    rows = [obs(s, 0.49) for s in range(0, 100)]
    log = []
    backtest(rows, EarlyStable(), log=log)
    assert len(log) == 1 and log[0][1] <= 91  # sold at the first row at/after 90s

def test_unstable_open_skipped():
    rows = [obs(0, 0.40), obs(10, 0.55), obs(20, 0.40), obs(35, 0.49), obs(50, 0.49), obs(60, 0.49)]
    log = []
    assert backtest(rows, EarlyStable(), log=log) == 0 and not log

def test_no_entry_after_exit_time():
    rows = [obs(s, 0.60) for s in range(0, 85)] + [obs(95, 0.49), obs(100, 0.49)]
    log = []
    backtest(rows, EarlyStable(), log=log)
    assert not log
