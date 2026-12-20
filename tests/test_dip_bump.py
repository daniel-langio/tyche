from tyche.backtests.engine import backtest
from tyche.backtests.run_day import STRATEGIES, sides
from tyche.data.observations import Observation
from tyche.strategies.dip_bump import DipBump, DipBumpNo

def obs(sec, mid, half=0.01):
    return Observation(int(sec * 1000), 100.0, mid, mid - half, mid + half)

def test_buys_the_dip_sells_the_first_bump_once():
    mids = [0.5] * 12 + [0.25] * 5 + [0.32, 0.36, 0.40] + [0.2] * 10 + [0.25] * 10 + [0.6] * 5  # dips again later
    rows = [obs(s, m) for s, m in enumerate(mids)]
    log = []
    pnl = backtest(rows, DipBump(), log=log)
    assert len(log) == 1 and pnl > 0.05  # one round trip; the later dip and bump are ignored

def test_sells_anyway_at_3_minutes_without_a_bump():
    rows = [obs(s, 0.5) for s in range(12)] + [obs(s, 0.2) for s in range(12, 250)]
    log = []
    backtest(rows, DipBump(), log=log)
    assert len(log) == 1 and log[0][1] <= 181  # sold at the first row at or after 3:00, not the end
    assert log[0][1] < len(rows) - 1

def test_no_entry_after_the_time_stop():
    rows = [obs(s, 0.5) for s in range(185)] + [obs(s, 0.2) for s in range(185, 230)]
    log = []
    backtest(rows, DipBump(), log=log)
    assert not log

def test_no_entry_when_never_cheap():
    log = []
    assert backtest([obs(s, 0.5) for s in range(40)], DipBump(), log=log) == 0 and not log

def test_no_side_trades_the_other_token():
    mids = [0.5] * 12 + [0.75] * 5 + [0.68, 0.64, 0.60]  # YES high = NO cheap, then NO bumps
    rows = [obs(s, m) for s, m in enumerate(mids)]
    log = []
    assert backtest(rows, DipBumpNo(), side="no", log=log) > 0.05 and len(log) == 1
    assert sides("dip_bump_no") == ("no",) and "dip_bump" in STRATEGIES
