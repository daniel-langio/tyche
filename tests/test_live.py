import json
import random
from tyche.backtests.engine import backtest
from tyche.backtests.run_day import STRATEGIES, make_signal, sides
from tyche.data.observations import Observation
from tyche.live import feed
from tyche.live.paper import IDEAL, FillModel, LiveArm, make_arms, observation, token_levels, walk
from tyche.live.report import render, summarize

def synthetic_market(seed: int, seconds: int = 300):
    """A 1 Hz market with a drifting BTC, a noisy YES quote that lags it, and a real spread."""
    rng = random.Random(seed)
    btc, mid, rows = 70000.0, 0.5, []
    for s in range(seconds):
        btc += rng.gauss(0.4 if seed % 2 else -0.4, 4.0)
        target = min(0.97, max(0.03, 0.5 + (btc - 70000) / 150))
        mid = min(0.97, max(0.03, mid + 0.2 * (target - mid) + rng.gauss(0, 0.02)))
        rows.append(Observation(s * 1000 + 1, btc, mid, max(0.0, mid - 0.01), min(1.0, mid + 0.01)))
    return rows

def test_live_arms_match_the_backtest_engine_exactly():
    traded = set()
    for seed in range(6):
        rows = synthetic_market(seed)
        up = rows[-1].btc_price >= rows[0].btc_price
        for name in STRATEGIES:
            for side in sides(name):
                arm = LiveArm(name, side, IDEAL)
                for row in rows:
                    arm.on_row(row)
                arm.settle(up)
                settled = backtest(rows, make_signal(name), side=side, settle=True)
                mtm = backtest(rows, make_signal(name), side=side)
                assert abs(sum(t["pnl"] for t in arm.trades) - settled) < 1e-9, (name, side, seed)
                assert abs(sum(t["pnl_mtm"] for t in arm.trades) - mtm) < 1e-9, (name, side, seed)
                if arm.trades:
                    traded.add(arm.label)
    assert len(traded) >= 8  # the comparison is only meaningful if many arms actually trade

def test_best_quotes_takes_the_best_level_whatever_the_order():
    book = {"bids": [{"price": "0.07"}, {"price": "0.51"}, {"price": "0.09"}],
            "asks": [{"price": "0.99"}, {"price": "0.52"}, {"price": "0.60"}]}
    assert feed.best_quotes(book) == (0.51, 0.52)
    assert feed.best_quotes({"bids": [], "asks": []}) is None
    assert feed.best_quotes({"bids": [{"price": "0.6"}], "asks": [{"price": "0.5"}]}) is None  # crossed
    # a decided market empties one side: YES collapsing has no bids, YES certain has no asks
    assert feed.best_quotes({"bids": [], "asks": [{"price": "0.01"}]}) == (0.0, 0.01)
    assert feed.best_quotes({"bids": [{"price": "0.99"}], "asks": []}) == (0.99, 1.0)

def test_outcome_parsing():
    market = {"closed": True, "outcomes": '["Up", "Down"]', "outcomePrices": '["1", "0"]'}
    assert feed.parse_outcome(market) is True
    assert feed.parse_outcome({**market, "outcomePrices": '["0", "1"]'}) is False
    assert feed.parse_outcome({**market, "closed": False}) is None
    assert feed.parse_outcome({**market, "outcomePrices": '["0.52", "0.48"]'}) is None

def test_settlement_pays_one_or_zero_by_side():
    rows = synthetic_market(1)
    yes_arm = LiveArm("fair_value", "yes")
    yes_arm.entry, yes_arm.rows = 0.40, rows
    yes_arm.settle(True)
    assert abs(yes_arm.trades[0]["pnl"] - 0.60) < 1e-12
    no_arm = LiveArm("fair_value_no", "no")
    no_arm.entry, no_arm.rows = 0.40, rows
    no_arm.settle(True)  # Up won, so the NO share pays 0
    assert abs(no_arm.trades[0]["pnl"] + 0.40) < 1e-12

def test_report_aggregates_trades(tmp_path):
    path = tmp_path / "run.jsonl"
    lines = [{"type": "market", "market": "m1"},
             {"type": "trade", "arm": "a", "pnl": 0.4, "pnl_mtm": 0.1, "entry": 0.6, "proxy_outcome": False},
             {"type": "trade", "arm": "a", "pnl": -0.5, "pnl_mtm": -0.5, "entry": 0.5, "proxy_outcome": True}]
    path.write_text("\n".join(json.dumps(x) for x in lines))
    summary = summarize([path])
    assert summary["markets"] == 1 and summary["arms"]["a"]["trades"] == 2 and summary["arms"]["a"]["wins"] == 1
    assert "a" in render(summary)

def test_arm_set_covers_every_strategy_side():
    labels = [a.label for a in make_arms()]
    assert len(labels) == len(set(labels)) == sum(len(sides(n)) for n in STRATEGIES)
    assert observation(5, 100.0, 0.4, 0.5).market_probability == 0.45

def test_next_utc_midnight_is_a_market_window_start():
    from tyche.live.paper import WINDOW, next_utc_midnight
    day = 1797811200  # 2026-12-21 00:00:00 UTC
    assert next_utc_midnight(day - 1) == day
    assert next_utc_midnight(day) == day + 86400  # strictly after
    assert next_utc_midnight(day - 3600 * 5) == day and day % WINDOW == 0

def test_parse_window_accepts_keyword_unix_and_offset_times():
    from tyche.live.paper import parse_window
    day = 1797811200  # 2026-12-21 00:00 UTC
    assert parse_window("next-midnight", day - 10) == day
    assert parse_window(str(day), 0) == day
    assert parse_window("2026-12-21T00:00:00+00:00", 0) == day
    assert parse_window("2026-12-21T03:00:00+03:00", 0) == day  # the same instant, written in UTC+3
    try:
        parse_window("2026-12-21T00:01:00+00:00", 0)
        assert False, "must reject a time that is not a market open"
    except SystemExit:
        pass

def test_parse_window_next_and_now_use_modulo():
    from tyche.live.paper import parse_window
    base = 1797802200  # a 5-minute boundary
    assert parse_window("now", base + 137) == base
    assert parse_window("next", base + 137) == base + 300
    assert parse_window("next", base) == base + 300  # strictly ahead, never more than 5 minutes away
    assert 0 < parse_window("next", base + 299.9) - (base + 299.9) <= 300

def test_latency_summary_and_line():
    from tyche.live.paper import latency_line, percentile, summarize_latency
    assert percentile([], .5) is None and percentile([1.0], .95) == 1.0
    assert percentile([0.1, 0.2, 0.3, 0.4, 0.5], .5) == 0.3
    lat = summarize_latency([0.5, 0.6, 0.55, 0.9], [1.0, 0.9, 1.1, 1.0], [0.002, 0.0015, 0.0018], [1.0, 1.05, 0.98], 1, 8)
    assert lat["book_median_s"] == 0.6 and lat["btc_median_s"] == 1.0 and lat["arms_median_ms"] == 1.8
    assert lat["interval_median_s"] == 1.0 and lat["failed_requests"] == 1 and lat["requests"] == 8
    assert "book median 0.6s" in latency_line(lat) and "1/8 requests failed" in latency_line(lat)

def test_timed_returns_none_when_the_request_fails():
    from tyche.live.paper import timed
    value, seconds = timed(lambda: 1 / 0)
    assert value is None and seconds >= 0
    assert timed(lambda x: x + 1, 2)[0] == 3

def test_a_failing_strategy_is_switched_off_but_never_stops_the_others():
    import tyche.live.paper as paper
    rows = synthetic_market(2, 60)
    good, bad = paper.LiveArm("momentum", "yes"), paper.LiveArm("momentum", "yes")
    calls = {"n": 0}
    def explode(history):
        calls["n"] += 1
        if calls["n"] == 5:
            raise RuntimeError("boom")
        return 0
    bad.signal = explode
    for row in rows:
        good.on_row(row)
        bad.on_row(row)
    assert bad.error == "RuntimeError: boom" and calls["n"] == 5  # switched off after the first error
    assert good.error is None and len(good.rows) == len(rows)

def test_observation_rejects_an_invalid_quote_with_value_error():
    from tyche.live.paper import observation
    try:
        observation(1, 100.0, 0.7, 0.6)  # bid above ask
        assert False, "must raise"
    except ValueError:
        pass  # run_market catches this and drops the one sample

def test_settlement_line_and_market_pnl(tmp_path):
    import io, json
    from contextlib import redirect_stdout
    import tyche.live.paper as paper
    rows = synthetic_market(1, 60)
    winner, loser, idle = paper.LiveArm("fair_value", "yes"), paper.LiveArm("momentum", "yes"), paper.LiveArm("dip_bump", "yes")
    winner.entry, winner.rows = 0.40, rows   # held YES at 0.40
    loser.entry, loser.rows = 0.70, rows
    idle.rows = rows
    state = {"arms": [winner, loser, idle], "slug": "btc-updown-5m-1", "window": 1, "rows": 60,
             "first_btc": 100.0, "last_btc": 101.0, "latency": None, "joined_at_s": 0.0}
    paper.SESSION.update(total=1.0, markets=0)
    out = tmp_path / "run.jsonl"
    buf = io.StringIO()
    with redirect_stdout(buf):
        paper.finish(state, True, False, out)
    line = buf.getvalue()
    assert "settled btc-updown-5m-1 Up (Polymarket)" in line and "2 arms traded, 2 trades" in line
    assert "market total +$0.90" in line and "best fair_value +$0.60" in line and "worst momentum +$0.30" in line
    assert "job total +$1.90" in line
    market = [json.loads(x) for x in out.read_text().splitlines() if '"type":"market"' in x][0]
    assert market["pnl_total"] == 0.9 and market["pnl_by_arm"] == {"fair_value": 0.6, "momentum": 0.3} and market["trades"] == 2
    assert "no arm traded" in paper.settlement_line("m", False, True, {}, 0, -0.5) and "-$0.50" in paper.settlement_line("m", False, True, {}, 0, -0.5)


# --- realistic fills ---------------------------------------------------------
def quote_row(ts_ms, bid, ask):
    return Observation(ts_ms, 100.0, (bid + ask) / 2, bid, ask)

def arm_with(signal, model, side="yes"):
    arm = LiveArm("momentum", side, model)
    arm.signal = signal
    return arm

def test_walk_averages_the_levels_and_refuses_a_thin_book():
    assert abs(walk([(0.50, 2), (0.52, 10)], 5) - (2 * 0.50 + 3 * 0.52) / 5) < 1e-12
    assert walk([(0.50, 2)], 5) is None and walk([], 5) is None

def test_no_token_levels_are_mirrored_from_the_yes_book():
    bids, asks = [(0.40, 7), (0.30, 9)], [(0.45, 3), (0.60, 4)]
    buy_no, sell_no = token_levels("no", bids, asks)
    assert [round(p, 2) for p, _ in buy_no] == [0.60, 0.70] and [z for _, z in buy_no] == [7, 9]  # NO asks, best first
    assert [round(p, 2) for p, _ in sell_no] == [0.55, 0.40]  # NO bids, best first

def test_buy_waits_for_latency_and_pays_the_walked_price():
    arm = arm_with(lambda rows: 1, FillModel(shares=5, latency_s=0.5, max_slippage=0.05))
    book = ([(0.49, 100)], [(0.50, 2), (0.52, 10)])
    arm.on_row(quote_row(1000, 0.49, 0.50), book, 10**9)   # signal here
    arm.on_row(quote_row(1200, 0.49, 0.50), book, 10**9)   # only 200 ms later: too early to fill
    assert arm.entry is None
    arm.on_row(quote_row(1600, 0.49, 0.50), book, 10**9)   # 600 ms: filled, average of the two levels
    assert abs(arm.entry - 0.512) < 1e-9 and arm.entry_signal["latency_ms"] == 600

def test_a_price_that_ran_away_or_a_thin_book_is_a_missed_fill():
    model = FillModel(shares=5, latency_s=0.3, max_slippage=0.02, retry_s=3)
    thin = arm_with(lambda rows: 1, model)
    for t in range(0, 6000, 1000):
        thin.on_row(quote_row(t, 0.49, 0.50), ([(0.49, 50)], [(0.50, 2)]), 10**9)
    assert thin.entry is None and thin.gave_up and thin.misses[0]["reason"] == "book too thin for the order"
    drift = arm_with(lambda rows: 1, model)
    drift.on_row(quote_row(0, 0.49, 0.50), ([(0.49, 50)], [(0.50, 50)]), 10**9)   # signal at 0.50
    for t in range(1000, 6000, 1000):
        drift.on_row(quote_row(t, 0.59, 0.60), ([(0.59, 50)], [(0.60, 50)]), 10**9)  # now 0.60: 10 cents worse
    assert drift.entry is None and drift.gave_up and drift.misses[0]["reason"] == "price moved away"

def test_no_fill_as_the_market_closes():
    end = 300_000
    arm = arm_with(lambda rows: 1, FillModel(latency_s=0.3, close_buffer_s=2.0))
    arm.on_row(quote_row(end - 1500, 0.49, 0.50), ([(0.49, 50)], [(0.50, 50)]), end)   # signal 1.5 s before the close
    arm.on_row(quote_row(end - 500, 0.49, 0.50), ([(0.49, 50)], [(0.50, 50)]), end)    # next sample is inside the buffer
    assert arm.entry is None and arm.gave_up and arm.misses[0]["reason"] == "market closing"

def test_a_sell_with_no_bids_is_retried_until_bids_appear():
    arm = arm_with(lambda rows: -1, FillModel(shares=5, latency_s=0.3))
    arm.entry, arm.entry_ms, arm.entry_signal = 0.50, 0, {"signal_price": 0.50, "latency_ms": 400}
    arm.on_row(quote_row(1000, 0.0, 0.01), ([], [(0.01, 50)]), 10**9)      # exit signal; the book has no bids
    arm.on_row(quote_row(2000, 0.0, 0.01), ([], [(0.01, 50)]), 10**9)
    assert arm.entry == 0.50 and not arm.trades                              # still holding
    arm.on_row(quote_row(3000, 0.04, 0.05), ([(0.04, 10)], [(0.05, 50)]), 10**9)
    assert arm.entry is None and abs(arm.trades[0]["exit"] - 0.04) < 1e-12 and abs(arm.trades[0]["pnl"] + 0.46) < 1e-12
