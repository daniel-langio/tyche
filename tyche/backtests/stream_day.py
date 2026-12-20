"""Stream a day's markets from Drive one at a time: download, normalize, backtest all strategies, discard.

Stops after `--limit` tested markets. Never fabricates data; markets lacking
raw files are skipped and reported.
"""
import argparse
import json
import tempfile
from pathlib import Path
from ..data.drive_sync import iter_markets
from ..data.historical import load_market_csv
from .engine import backtest
from .run_day import STRATEGIES

def stream(markets, strategies, limit: int = 50) -> dict:
    """markets: iterable of (name, observations_csv_text), consumed lazily.

    Each market is downloaded once and run through every strategy.
    """
    reports = {k: {"strategy": k, "limit": limit, "tested_markets": 0, "results": []} for k in strategies}
    tested = 0
    for name, text in markets:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "observations.csv"
            path.write_text(text, encoding="utf-8")
            rows = load_market_csv(path)
        tested += 1
        line = []
        for k in strategies:
            signal = STRATEGIES[k]() if k == "trend_following" else STRATEGIES[k]
            pnl = backtest(rows, signal)
            reports[k]["results"].append({"market": name, "pnl_per_share_usd": round(pnl, 8), "observations": len(rows)})
            line.append(f"{k}={pnl:.4f}")
        print(f"{tested}/{limit} {name} {' '.join(line)}", flush=True)
        if tested >= limit:
            break
    for r in reports.values():
        r["tested_markets"] = len(r["results"])
        r["total_pnl_per_share_usd"] = round(sum(x["pnl_per_share_usd"] for x in r["results"]), 8)
        r["limitations"] = "One YES share per market; next-observation bid/ask; no slippage, fees, settlement, or market depth."
    return reports

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder-id", required=True)
    parser.add_argument("--date", default="2026-11-04")
    parser.add_argument("--strategies", nargs="+", choices=STRATEGIES, default=list(STRATEGIES))
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--output", type=Path, default=Path("results/stream.json"))
    args = parser.parse_args()
    reports = stream(iter_markets(args.folder_id, args.date, 288), args.strategies, args.limit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"date": args.date, "reports": reports}, indent=2) + "\n", encoding="utf-8")
    for k, r in reports.items():
        print(f"{k}: {r['tested_markets']} markets; PnL/share: {r['total_pnl_per_share_usd']}")

if __name__ == "__main__":
    main()
