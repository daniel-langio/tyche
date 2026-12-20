"""Walk-forward test of the mixed strategy on a Drive day: fit on the first --train markets,
score on the following markets (never on the ones it learned from)."""
import argparse
import json
import tempfile
from pathlib import Path
from ..data.drive_sync import iter_local_markets, iter_markets
from ..data.historical import load_market_csv
from .engine import backtest
from .mixed import ARMS, _signal, fit, run_mixed
from .run_day import arm_name

def _load(text):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "observations.csv"
        path.write_text(text, encoding="utf-8")
        return load_market_csv(path)

def evaluate(train, test, min_trades: int = 8) -> dict:
    policy, stats = fit(train, min_trades)
    def total(f, markets):
        return round(sum(f(rows) for rows in markets), 6)
    def score(f, markets, settle=False):
        """f(rows, log, settle) -> pnl. Win rate is winning markets / played markets, of all markets."""
        pnls, played = [], []
        for rows in markets:
            log = []
            pnl = f(rows, log, settle)
            pnls.append(pnl)
            if log:
                played.append(pnl)
        return {"pnl": round(sum(pnls), 6), "win_rate": f"{sum(p > 0 for p in played)}/{len(played)}",
                "markets": len(markets)}
    mixed = lambda r, log, settle: run_mixed(r, policy, settle=settle, log=log)
    arms = {arm_name(n, s): score(lambda r, log, st, n=n, s=s: backtest(r, _signal(n), side=s, settle=st, log=log), test)
            for n, s in ARMS}
    return {
        "train_markets": len(train), "test_markets": len(test),
        "policy": {f"{p}/{l}": arm_name(*a) for (p, l), a in sorted(policy.items())},
        "learned": {f"{p}/{l}": {arm_name(*a): {"trades": n, "mean_pnl": round(m, 4)}
                                 for a, (n, m) in sorted(arms_.items())}
                    for (p, l), arms_ in sorted(stats.items())},
        "train_mixed": score(mixed, train),
        "test_mixed": score(mixed, test),
        "test_mixed_settled": score(mixed, test, settle=True),
        "test_arms": arms,
    }

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder-id")
    parser.add_argument("--local", type=Path, help="read synced observations.csv files from this directory instead of Drive")
    parser.add_argument("--date", default="2026-11-04")
    parser.add_argument("--train", type=int, default=80)
    parser.add_argument("--test", type=int, default=40)
    parser.add_argument("--output", type=Path, default=Path("results/mixed.json"))
    args = parser.parse_args()
    rows_all = []
    if not args.local and not args.folder_id:
        parser.error("give --folder-id or --local")
    markets = iter_local_markets(args.local, args.date, 288) if args.local else iter_markets(args.folder_id, args.date, 288)
    for i, (name, text) in enumerate(markets, 1):
        rows_all.append(_load(text))
        print(f"loaded {i}/{args.train + args.test} {name}", flush=True)
        if i >= args.train + args.test:
            break
    report = evaluate(rows_all[:args.train], rows_all[args.train:])
    report["date"] = args.date
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "learned"}, indent=1))

if __name__ == "__main__":
    main()
