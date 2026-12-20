"""Walk-forward test of the mixed strategy on a Drive day: fit on the first --train markets,
score on the following markets (never on the ones it learned from)."""
import argparse
import json
import tempfile
from pathlib import Path
from ..data.drive_sync import iter_markets
from ..data.historical import load_market_csv
from .engine import backtest
from .mixed import ARMS, _signal, fit, run_mixed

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
        """f(rows, log, settle) -> pnl. Returns PnL plus win rate over markets that were played."""
        pnls = []
        for rows in markets:
            log = []
            pnl = f(rows, log, settle)
            if log:
                pnls.append(pnl)
        wins = sum(p > 0 for p in pnls)
        return {"pnl": total(lambda r: f(r, [], settle), markets), "win_rate": f"{wins}/{len(pnls)}"}
    mixed = lambda r, log, settle: run_mixed(r, policy, settle=settle, log=log)
    arms = {f"{n}{'' if s == 'yes' else '_inverse'}": score(lambda r, log, st, n=n, s=s: backtest(r, _signal(n), side=s, settle=st, log=log), test)
            for n, s in ARMS}
    return {
        "train_markets": len(train), "test_markets": len(test),
        "policy": {f"{p}/{l}": f"{a[0]}{'' if a[1] == 'yes' else '_inverse'}" for (p, l), a in sorted(policy.items())},
        "learned": {f"{p}/{l}": {f"{a[0]}{'' if a[1] == 'yes' else '_inverse'}": {"trades": n, "mean_pnl": round(m, 4)}
                                 for a, (n, m) in sorted(arms_.items())}
                    for (p, l), arms_ in sorted(stats.items())},
        "train_mixed": score(mixed, train),
        "test_mixed": score(mixed, test),
        "test_mixed_settled": score(mixed, test, settle=True),
        "test_arms": arms,
    }

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder-id", required=True)
    parser.add_argument("--date", default="2026-11-04")
    parser.add_argument("--train", type=int, default=80)
    parser.add_argument("--test", type=int, default=40)
    parser.add_argument("--output", type=Path, default=Path("results/mixed.json"))
    args = parser.parse_args()
    rows_all = []
    for i, (name, text) in enumerate(iter_markets(args.folder_id, args.date, 288), 1):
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
