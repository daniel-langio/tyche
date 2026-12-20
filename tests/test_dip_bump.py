from tyche.backtests.engine import backtest
from tyche.backtests.run_day import STRATEGIES, sides
from tyche.data.observations import Observation
from tyche.strategies.dip_bump import DipBump, DipBumpNo, DipBumpTurn, DipBumpTurnNo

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


def ramp(start, step, n):
    return [(round(start + step * k, 4), 1) for k in range(1, n + 1)]

def test_turn_mode_waits_for_a_sustained_climb_not_the_low():
    # open 0.50, dip to 0.30, then a steady climb of 0.4c per second
    rows = series((0.5, 12), (0.45, 2), (0.35, 3), (0.30, 4), *ramp(0.30, 0.004, 12), (0.45, 8))
    low_log, turn_log = [], []
    backtest(rows, DipBump(), log=low_log)
    backtest(rows, DipBumpTurn(), log=turn_log)
    assert low_log and turn_log and turn_log[0][0] >= low_log[0][0] + 10  # enters 10+ seconds after the low
    assert backtest(rows, DipBumpTurn()) > 0

def test_turn_mode_ignores_a_one_tick_uptick():
    # a single up-tick after the low is not a trend
    log = []
    backtest(series((0.5, 12), (0.30, 6), (0.32, 1), (0.30, 1), (0.31, 1), (0.30, 20)), DipBumpTurn(), log=log)
    assert not log

def test_turn_mode_skips_a_falling_market():
    log = []
    backtest(series((0.5, 12), (0.45, 3), (0.40, 3), (0.35, 3), (0.30, 3), (0.25, 3), (0.20, 30)), DipBumpTurn(), log=log)
    assert not log  # never climbs, so never buys

def test_turn_mode_skips_when_the_bump_is_already_spent():
    # dips to 0.30, then jumps straight to 0.40 (10c above the low): the bump has already happened
    log = []
    backtest(series((0.5, 12), (0.30, 8), (0.40, 30)), DipBumpTurn(), log=log)
    assert not log

def test_turn_variants_registered():
    assert sides("dip_bump_turn") == ("yes",) and sides("dip_bump_turn_no") == ("no",)
