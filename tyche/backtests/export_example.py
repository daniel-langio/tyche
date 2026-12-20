"""Export real example markets for late_lockin: first win, first loss (else first no-entry).

Prints one `EXAMPLE_JSON::{...}` line per market with per-second BTC, YES bid/ask and
implied P(Up) taken from the recorded data, plus the entry and the settled result.
"""
import argparse
import json
import tempfile
from pathlib import Path
from ..data.drive_sync import iter_markets
from ..data.historical import load_market_csv
from ..strategies.edge import Features, LateLockIn
from .engine import backtest

def series(rows):
    feats, out, idx = Features(), [], 0
    for sec in range(300):
        while idx + 1 < len(rows) and (rows[idx + 1].timestamp_ms - rows[0].timestamp_ms) / 1000 <= sec:
            idx += 1
        x = feats.update(rows[:idx + 1])
        r = rows[idx]
        out.append({"s": sec, "btc": r.btc_price, "bid": r.bid, "ask": r.ask,
                    "implied": None if x["implied"] is None else round(x["implied"], 4),
                    "sigma": round(x["sigma"], 3)})
    return out

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder-id", required=True)
    parser.add_argument("--date", default="2026-11-04")
    args = parser.parse_args()
    win = other = None
    for name, text in iter_markets(args.folder_id, args.date, 288):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "o.csv"
            path.write_text(text, encoding="utf-8")
            rows = load_market_csv(path)
        log = []
        pnl = backtest(rows, LateLockIn(), settle=True, log=log)
        entry = None
        if log:
            e = rows[log[0][0]]
            entry = {"sec": round((e.timestamp_ms - rows[0].timestamp_ms) / 1000, 1), "ask": e.ask}
        info = {"market": name, "date": args.date, "pnl_settled": round(pnl, 4), "entry": entry,
                "btc_up": rows[-1].btc_price >= rows[0].btc_price, "series": series(rows)}
        if entry and pnl > 0 and win is None:
            win = info
        elif other is None and (not entry or pnl < 0) and (entry or win):
            other = info
        if win and other:
            break
    for tag, info in (("win", win), ("other", other)):
        if info:
            print("EXAMPLE_JSON::" + json.dumps({"kind": tag, **info}, separators=(",", ":")))

if __name__ == "__main__":
    main()
