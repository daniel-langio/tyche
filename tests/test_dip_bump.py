from tyche.backtests.engine import backtest
from tyche.backtests.run_day import STRATEGIES, sides
from tyche.data.observations import Observation
from tyche.strategies.dip_bump import DipBump, DipBumpNo

def obs(sec, mid, half=0.01):
    return Observation(int(sec * 1000), 100.0, mid, mid - half, mid + half)

def series(*segments):
    mids = [m for m, n in segments for _ in range(n)]
    return [obs(s, m) for s, m in enumerate(mids)]

def test_buys_the_low_sells_the_first_bump_once():
    # opens 0.50, falls to 0.30 (a 20c dip), bumps to 0.40+, later dips and bumps again
    rows = series((0.5, 12), (0.45, 2), (0.35, 3), (0.30, 3), (0.34, 2), (0.42, 3), (0.2, 10), (0.6, 10))
    log = []
    pnl = backtest(rows, DipBump(), log=log)
    assert len(log) == 1 and pnl > 0.03  # one round trip; the second dip is ignored

def test_sells_anyway_at_3_minutes_without_a_bump():
    rows = series((0.5, 12), (0.3, 240))
    log = []
    backtest(rows, DipBump(), log=log)
    assert len(log) == 1 and 180 <= log[0][1] <= 182 and log[0][1] < len(rows) - 1

def test_no_entry_when_the_price_never_drops_enough():
    log = []
    backtest(series((0.5, 12), (0.45, 30)), DipBump(), log=log)  # only 5c below the open
    assert not log

def test_only_buys_at_the_lowest_ask_so_far():
    # falls to 0.30, rebounds to 0.40 (still 10c under open, but above the low) and stays
    rows = series((0.5, 8), (0.30, 3), (0.40, 40))
    log = []
    backtest(rows, DipBump(min_elapsed=20), log=log)  # first eligible second is after the low
    assert not log

def test_no_entry_after_the_time_stop():
    log = []
    backtest(series((0.5, 185), (0.2, 45)), DipBump(), log=log)
    assert not log

def test_no_side_trades_the_other_token():
    rows = series((0.5, 12), (0.6, 2), (0.7, 3), (0.8, 3), (0.74, 2), (0.66, 2), (0.58, 3))  # YES rises = NO falls, then NO bumps
    log = []
    assert backtest(rows, DipBumpNo(), side="no", log=log) > 0.05 and len(log) == 1
    assert sides("dip_bump_no") == ("no",) and "dip_bump" in STRATEGIES
