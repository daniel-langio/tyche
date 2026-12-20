"""Stream a day's markets from Drive one at a time: download, normalize, backtest, discard.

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

def stream(markets, strategy: str, limit: int = 50) -> dict:
    """markets: iterable of (name, observations_csv_text). Consumed lazily."""
    results = []
    for name, text in markets:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "observations.csv"
            path.write_text(text, encoding="utf-8")
            rows = load_market_csv(path)
        signal = STRATEGIES[strategy]() if strategy == "trend_following" else STRATEGIES[strategy]
        pnl = backtest(rows, signal)
        results.append({"market": name, "pnl_per_share_usd": round(pnl, 8), "observations": len(rows)})
        print(f"{len(results)}/{limit} {name} pnl={pnl:.4f}", flush=True)
        if len(results) >= limit:
            break
    return {"strategy": strategy, "limit": limit, "tested_markets": len(results),
            "total_pnl_per_share_usd": round(sum(x["pnl_per_share_usd"] for x in results), 8),
            "results": results,
            "limitations": "One YES share per market; next-observation bid/ask; no slippage, fees, settlement, or market depth."}

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder-id", required=True)
    parser.add_argument("--date", default="2026-11-04")
    parser.add_argument("--strategy", choices=STRATEGIES, default="trend_following")
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--output", type=Path, default=Path("results/stream.json"))
    args = parser.parse_args()
    report = stream(iter_markets(args.folder_id, args.date, 288), args.strategy, args.limit)
    report["date"] = args.date
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{report['tested_markets']} markets; PnL/share: {report['total_pnl_per_share_usd']}")

if __name__ == "__main__":
    main()
