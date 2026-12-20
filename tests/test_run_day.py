from datetime import datetime, timezone
from tyche.backtests.run_day import run

def test_missing_markets_reported(tmp_path):
    report = run(tmp_path, "2026-11-04", "momentum", count=2)
    assert report["tested_markets"] == 0
    assert len(report["missing_markets"]) == 2
    assert report["total_pnl_per_share_usd"] == 0

def test_one_market(tmp_path):
    start = int(datetime(2026, 11, 4, tzinfo=timezone.utc).timestamp())
    folder = tmp_path / "2026-11-04" / f"btc-updown-5m-{start}"
    folder.mkdir(parents=True)
    (folder / "observations.csv").write_text(
        "timestamp_ms,btc_price,market_probability,bid,ask\n"
        "1,100,0.5,0.48,0.52\n"
        "2,101,0.5,0.49,0.53\n"
        "3,102,0.5,0.50,0.54\n"
        "4,103,0.5,0.51,0.55\n"
        "5,104,0.5,0.52,0.56\n"
        "6,105,0.5,0.53,0.57\n"
        "7,106,0.5,0.54,0.58\n")
    report = run(tmp_path, "2026-11-04", "momentum", count=1)
    assert report["tested_markets"] == 1
    assert not report["missing_markets"]

def test_normalize_asof_join():
    from tyche.data.normalize import normalize
    btc = "timestamp,btc_price,exchange\n2026-11-04 00:00:00,100,x\n2026-11-04 00:00:01,101,x\n"
    book = ("market_slug,timestamp,best_bid,best_ask\n"
            "m,2026-11-04 00:00:00.500,0.4,0.5\n"
            "m,2026-11-04 00:00:00.600,0.4,0.5\n"
            "m,2026-11-04 00:00:01.500,0.41,0.5\n"
            "m,2026-11-04 00:00:02.000,,\n")
    lines = normalize(btc, book).splitlines()
    assert lines[1:] == ["1793750400500,100.0,0.450000,0.4,0.5",
                         "1793750401500,101.0,0.455000,0.41,0.5"]

def test_stream_stops_at_limit():
    from tyche.backtests.stream_day import stream
    text = "timestamp_ms,btc_price,market_probability,bid,ask\n" + "".join(
        f"{i},{100+i},0.5,0.48,0.52\n" for i in range(1, 8))
    pulled = []
    def markets():
        for n in range(10):
            pulled.append(n)
            yield f"m{n}", text
    reports = stream(markets(), ["trend_following", "momentum", "mean_reversion"], limit=3)
    assert {r["tested_markets"] for r in reports.values()} == {3}
    assert len(pulled) == 3  # lazy: never fetched market 4

def test_inverse_and_settlement():
    from tyche.backtests.engine import backtest
    from tyche.data.observations import Observation
    rows = [Observation(i, 100 + i, 0.5, 0.48, 0.52) for i in range(1, 5)]  # BTC rises
    hold = lambda h: 1
    assert round(backtest(rows, hold, settle=True), 6) == round(1 - 0.52, 6)           # YES wins
    assert round(backtest(rows, hold, side="no", settle=True), 6) == round(0 - 0.52, 6)  # NO ask = 1-0.48
    assert round(backtest(rows, hold, side="no"), 6) == round((1 - 0.52) - (1 - 0.48), 6)  # sell NO at 1-ask
