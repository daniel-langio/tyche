import json
from tyche.live.readme import END, START, render, update_readme
from tyche.live.stats import compute

def write_run(path, start, markets, trades):
    lines = [{"type": "start", "ts": start}]
    lines += [{"type": "market", "market": m, "window": w, "rows": rows, "up": True, "proxy_outcome": False} for m, w, rows in markets]
    lines += [{"type": "trade", "arm": arm, "market": m, "window": w, "entry": e, "pnl": p, "pnl_mtm": q, "proxy_outcome": proxy}
              for arm, m, w, e, p, q, proxy in trades]
    lines.append({"type": "end", "ts": start + 100})
    path.write_text("\n".join(json.dumps(x) for x in lines))

def make_dir(tmp_path):
    runs = tmp_path / "runs"; runs.mkdir()
    write_run(runs / "run-1.jsonl", 1000, [("m1", 300, 290), ("m2", 600, 300)],
              [("fair_value_v3", "m1", 300, 0.5, 0.5, 0.4, False), ("fair_value_v3", "m2", 600, 0.6, -0.6, -0.6, False)])
    write_run(runs / "run-2.jsonl", 5000, [("m3", 900, 280)],
              [("fair_value_v3", "m3", 900, 0.4, 0.6, 0.5, True), ("fair_value_v3", "m3", 900, 0.4, -0.1, -0.1, False)])
    return tmp_path

def test_all_time_and_last_run_stats(tmp_path):
    stats = compute(make_dir(tmp_path))
    allt, last = stats["all_time"], stats["last_run"]
    assert allt["runs"] == 2 and allt["markets_observed"] == 3 and last["runs"] == 1 and last["markets_observed"] == 1
    a = allt["arms"]["fair_value_v3"]
    assert a["markets_played"] == 3 and a["trades"] == 4 and a["wins"] == 2  # m1 win, m2 loss, m3 +0.5 net win
    assert abs(a["pnl"] - 0.4) < 1e-9 and a["proxy_settled_trades"] == 1
    assert abs(a["max_drawdown"] - 0.6) < 1e-9  # +0.5 then -0.6
    assert last["arms"]["fair_value_v3"]["trades"] == 2 and last["file"] == "run-2.jsonl"
    assert allt["samples_per_market"] == 290 and abs(allt["measured_hz"] - 290 / 300) < 1e-3

def test_readme_block_renders_and_is_idempotent(tmp_path):
    stats = compute(make_dir(tmp_path))
    text = render(stats)
    assert "3 markets observed" in text and "fair_value_v3" in text and "Data frequency" in text and "Decision frequency" in text
    readme = tmp_path / "README.md"
    readme.write_text(f"intro\n{START}\nold\n{END}\noutro\n")
    update_readme(readme, stats); first = readme.read_text()
    update_readme(readme, stats)
    assert readme.read_text() == first and first.startswith("intro") and first.endswith("outro\n") and "old" not in first

def test_empty_state(tmp_path):
    (tmp_path / "runs").mkdir()
    assert "No live runs recorded yet" in render(compute(tmp_path))

def test_local_markets_are_read_in_time_order_and_skip_gaps(tmp_path):
    from tyche.data.drive_sync import iter_local_markets
    midnight = 1793750400  # 2026-11-04 00:00 UTC
    for offset, text in ((0, "a"), (600, "c"), (300, "b")):
        folder = tmp_path / "2026-11-04" / f"btc-updown-5m-{midnight + offset}"
        folder.mkdir(parents=True)
        (folder / "observations.csv").write_text(text)
    (tmp_path / "2026-11-04" / f"btc-updown-5m-{midnight + 900}").mkdir()  # market without observations
    got = list(iter_local_markets(tmp_path, "2026-11-04"))
    assert [t for _, t in got] == ["a", "b", "c"] and got[0][0] == f"btc-updown-5m-{midnight}"
