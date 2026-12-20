"""Run independent strategy backtests on the first 250 UTC five-minute markets.

Requires actual normalized per-market observations.csv files. Missing or invalid
data are reported, never fabricated. A market is isolated from other markets.
"""
import argparse
import csv
import json
from pathlib import Path
from ..data.historical import load_market_csv
from .engine import backtest
from ..strategies.momentum import momentum
from ..strategies.mean_reversion import mean_reversion
from ..strategies.trend_following import TrendFollowing
from ..strategies.dip_bump import DipBump, DipBumpNo, DipBumpTurn, DipBumpTurnNo
from ..strategies.early_stable import EarlyStable
from ..strategies.edge import (CheapReversal, CheapReversalNo, EdgeMeanReversion, EdgeMomentum, EdgeTrendFollowing,
                               FairValue, FairValueNo, FairValueV2, FairValueV2No, FairValueV3, FairValueV3No, FairValueV4, FairValueV4No,
                               LateLockIn, LateLockInNo,
                               VolBreakout)

STRATEGIES = {
    "momentum": momentum,
    "mean_reversion": mean_reversion,
    "trend_following": TrendFollowing,
    "early_stable": EarlyStable,
    "vol_breakout": VolBreakout,
    "edge_momentum": EdgeMomentum,
    "edge_mean_reversion": EdgeMeanReversion,
    "edge_trend_following": EdgeTrendFollowing,
    "fair_value": FairValue,
    "fair_value_no": FairValueNo,
    "fair_value_v2": FairValueV2,
    "fair_value_v2_no": FairValueV2No,
    "fair_value_v3": FairValueV3,
    "fair_value_v3_no": FairValueV3No,
    "fair_value_v4": FairValueV4,
    "fair_value_v4_no": FairValueV4No,
    "cheap_reversal": CheapReversal,
    "cheap_reversal_no": CheapReversalNo,
    "late_lockin": LateLockIn,
    "late_lockin_no": LateLockInNo,
    "dip_bump": DipBump,
    "dip_bump_no": DipBumpNo,
    "dip_bump_turn": DipBumpTurn,
    "dip_bump_turn_no": DipBumpTurnNo,
}
# Strategies that already pick a side; every other one also runs as its inverse (NO).
NATIVE_SIDE = {"fair_value": "yes", "fair_value_no": "no", "fair_value_v2": "yes", "fair_value_v2_no": "no",
               "fair_value_v3": "yes", "fair_value_v3_no": "no",
               "fair_value_v4": "yes", "fair_value_v4_no": "no", "cheap_reversal": "yes", "cheap_reversal_no": "no",
               "late_lockin": "yes", "late_lockin_no": "no", "dip_bump": "yes", "dip_bump_no": "no",
               "dip_bump_turn": "yes", "dip_bump_turn_no": "no"}

def sides(name: str) -> tuple:
    return (NATIVE_SIDE[name],) if name in NATIVE_SIDE else ("yes", "no")

def arm_name(name: str, side: str) -> str:
    return name if name in NATIVE_SIDE or side == "yes" else f"{name}_inverse"

def make_signal(name: str):
    """Stateful strategies are classes and get a fresh instance per market."""
    f = STRATEGIES[name]
    return f() if isinstance(f, type) else f

def run(root: Path, date: str, strategy: str, count: int = 250) -> dict:
    if strategy not in STRATEGIES:
        raise ValueError(f"Unsupported executable strategy: {strategy}")
    if not 1 <= count <= 288:
        raise ValueError("count must be 1..288")
    from datetime import datetime, timezone
    midnight = int(datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    results = []
    missing = []
    for index in range(count):
        market = f"btc-updown-5m-{midnight + index * 300}"
        path = root / date / market / "observations.csv"
        if not path.is_file():
            missing.append(market)
            continue
        rows = load_market_csv(path)
        signal = make_signal(strategy)
        pnl = backtest(rows, signal, side=sides(strategy)[0])
        results.append({"market": market, "pnl_per_share_usd": round(pnl, 8), "observations": len(rows)})
    return {"date": date, "strategy": strategy, "requested_markets": count,
            "tested_markets": len(results), "missing_markets": missing,
            "total_pnl_per_share_usd": round(sum(x["pnl_per_share_usd"] for x in results), 8),
            "results": results,
            "limitations": "One YES share per market; next-observation bid/ask; no slippage, fees, settlement, or market depth."}

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("data/raw"))
    parser.add_argument("--date", default="2026-11-04")
    parser.add_argument("--strategy", choices=STRATEGIES, required=True)
    parser.add_argument("--count", type=int, default=250)
    parser.add_argument("--output", type=Path, default=Path("results/backtest.json"))
    args = parser.parse_args()
    report = run(args.root, args.date, args.strategy, args.count)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{report['tested_markets']}/{report['requested_markets']} markets; PnL/share: {report['total_pnl_per_share_usd']}")
    if report["missing_markets"]:
        raise SystemExit(f"Missing {len(report['missing_markets'])} normalized market CSV files; results incomplete")

if __name__ == "__main__":
    main()
