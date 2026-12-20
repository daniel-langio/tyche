"""Stream a day's markets from Drive one at a time: download, normalize, backtest all strategies, discard.

Stops after `--limit` tested markets. Never fabricates data; markets lacking
raw files are skipped and reported.
"""
import argparse
import json
import tempfile
from pathlib import Path
from ..data.drive_sync import iter_local_markets, iter_markets
from ..data.historical import load_market_csv
from .engine import backtest
from .run_day import NATIVE_SIDE, STRATEGIES, make_signal

def _variants(strategies):
    for k in strategies:
        if k in NATIVE_SIDE:
            yield k, k, NATIVE_SIDE[k]
        else:
            yield k, k, "yes"
            yield f"inverse_{k}", k, "no"  # same signal, trade NO instead of YES

def stream(markets, strategies, limit: int = 50) -> dict:
    """markets: iterable of (name, observations_csv_text), consumed lazily.

    Each market is downloaded once and run through every strategy and its
    inverse, both marked-to-market and held-to-settlement.
    """
    variants = list(_variants(strategies))
    reports = {n: {"strategy": n, "limit": limit, "results": []} for n, _, _ in variants}
    tested = 0
    for name, text in markets:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "observations.csv"
            path.write_text(text, encoding="utf-8")
            rows = load_market_csv(path)
        tested += 1
        line = []
        for vname, k, side in variants:
            def signal(k=k):
                return make_signal(k)
            log = []
            mtm = backtest(rows, signal(), side=side, log=log)
            settled = backtest(rows, signal(), side=side, settle=True)
            reports[vname]["results"].append({"market": name, "pnl_per_share_usd": round(mtm, 8),
                                              "settled_pnl_per_share_usd": round(settled, 8), "played": bool(log),
                                              "observations": len(rows)})
            line.append(f"{vname}={mtm:.2f}/{settled:.2f}")
        print(f"{tested}/{limit} {name} (mtm/settled) {' '.join(line)}", flush=True)
        if tested >= limit:
            break
    for r in reports.values():
        r["tested_markets"] = len(r["results"])
        r["total_pnl_per_share_usd"] = round(sum(x["pnl_per_share_usd"] for x in r["results"]), 8)
        r["total_settled_pnl_per_share_usd"] = round(sum(x["settled_pnl_per_share_usd"] for x in r["results"]), 8)
        played = [x for x in r["results"] if x["played"]]
        r["win_rate"] = f"{sum(x['pnl_per_share_usd'] > 0 for x in played)}/{len(played)}"
        r["win_rate_settled"] = f"{sum(x['settled_pnl_per_share_usd'] > 0 for x in played)}/{len(played)}"
        r["limitations"] = ("One share per market; next-observation bid/ask; no slippage, fees or depth. "
                            "Settled: a held share pays $1 only if its side wins (YES/Up: last BTC >= first BTC; NO/Down: otherwise), else $0; approximates the Chainlink rule.")
    return reports

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder-id", help="Google Drive folder (needs GOOGLE_SERVICE_ACCOUNT_JSON)")
    parser.add_argument("--local", type=Path, help="read synced observations.csv files from this directory instead of Drive")
    parser.add_argument("--date", default="2026-11-04")
    parser.add_argument("--strategies", nargs="+", choices=STRATEGIES, default=list(STRATEGIES))
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--output", type=Path, default=Path("results/stream.json"))
    args = parser.parse_args()
    if not args.local and not args.folder_id:
        parser.error("give --folder-id or --local")
    markets = iter_local_markets(args.local, args.date, 288) if args.local else iter_markets(args.folder_id, args.date, 288)
    reports = stream(markets, args.strategies, args.limit)
    if not any(r["tested_markets"] for r in reports.values()):
        raise SystemExit(f"no markets found for {args.date}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"date": args.date, "reports": reports}, indent=2) + "\n", encoding="utf-8")
    for k, r in reports.items():
        print(f"{k}: {r['tested_markets']} markets; mtm {r['total_pnl_per_share_usd']}; settled {r['total_settled_pnl_per_share_usd']}; wins {r['win_rate']} (settled {r['win_rate_settled']}) of {r['tested_markets']}")

if __name__ == "__main__":
    main()
