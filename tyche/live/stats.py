"""Compute all-time and last-run statistics per strategy arm from live_run/runs/*.jsonl.

Output (live_run/stats.json) is plain JSON so other tools can read it. Win rate is
winning markets / markets the arm traded in (a market's PnL is the sum of its trades).
Usage: python -m tyche.live.stats [live_run]
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

WINDOW_SECONDS = 300
TARGET_HZ = 1.0

def read_run(path: Path) -> dict:
    run = {"file": path.name, "start": None, "end": None, "markets": {}, "trades": [], "misses": []}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        kind = record["type"]
        if kind == "start":
            run["start"] = record["ts"]
        elif kind == "end":
            run["end"] = record["ts"]
        elif kind == "market":
            run["markets"][record["market"]] = record
        elif kind == "trade":
            run["trades"].append(record)
        elif kind == "miss":
            run["misses"].append(record)
    return run

def arm_stats(runs: list[dict]) -> dict:
    """Per-arm numbers over the given runs."""
    per_market = defaultdict(lambda: defaultdict(lambda: {"pnl": 0.0, "mtm": 0.0, "trades": 0, "paid": 0.0, "proxy": 0, "window": 0}))
    for run in runs:
        for t in run["trades"]:
            cell = per_market[t["arm"]][t["market"]]
            cell["pnl"] += t["pnl"]; cell["mtm"] += t["pnl_mtm"]; cell["trades"] += 1
            cell["paid"] += t["entry"]; cell["proxy"] += bool(t["proxy_outcome"]); cell["window"] = t["window"]
    missed = defaultdict(int)
    for run in runs:
        for miss in run.get("misses", []):
            missed[miss["arm"]] += 1
    out = {}
    for arm, markets in per_market.items():
        ordered = sorted(markets.values(), key=lambda c: c["window"])
        equity = peak = drawdown = 0.0
        for cell in ordered:
            equity += cell["pnl"]; peak = max(peak, equity); drawdown = max(drawdown, peak - equity)
        trades = sum(c["trades"] for c in ordered)
        pnl = sum(c["pnl"] for c in ordered)
        out[arm] = {"markets_played": len(ordered), "trades": trades,
                    "wins": sum(c["pnl"] > 0 for c in ordered), "pnl": round(pnl, 4),
                    "pnl_mtm": round(sum(c["mtm"] for c in ordered), 4),
                    "pnl_per_trade": round(pnl / trades, 4), "avg_price_paid": round(sum(c["paid"] for c in ordered) / trades, 4),
                    "max_drawdown": round(drawdown, 4), "proxy_settled_trades": sum(c["proxy"] for c in ordered),
                    "missed_fills": missed[arm]}
    return out

def scope(runs: list[dict]) -> dict:
    markets = [m for run in runs for m in run["markets"].values()]
    rows = [m["rows"] for m in markets]
    return {"runs": len(runs), "markets_observed": len(markets),
            "from": min((r["start"] for r in runs if r["start"]), default=None),
            "to": max((r["end"] or r["start"] for r in runs if r["start"]), default=None),
            "samples_per_market": round(sum(rows) / len(rows), 1) if rows else None,
            "measured_hz": round(sum(rows) / len(rows) / WINDOW_SECONDS, 3) if rows else None,
            "arms": arm_stats(runs)}

def compute(live_dir: Path) -> dict:
    runs = [read_run(p) for p in sorted((live_dir / "runs").glob("*.jsonl"))]
    runs = [r for r in runs if r["start"] is not None]
    runs.sort(key=lambda r: r["start"])
    return {"data_frequency": {"target_hz": TARGET_HZ,
                               "description": "one Polymarket order-book snapshot and one BTC price per sample"},
            "decision_frequency": {"description": "every strategy is evaluated on every new sample; a signal fills at the next sample"},
            "all_time": scope(runs), "last_run": {**scope(runs[-1:]), "file": runs[-1]["file"] if runs else None}}

def main() -> None:
    live_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "live_run")
    stats = compute(live_dir)
    (live_dir / "stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(f"{stats['all_time']['runs']} runs, {stats['all_time']['markets_observed']} markets")

if __name__ == "__main__":
    main()
