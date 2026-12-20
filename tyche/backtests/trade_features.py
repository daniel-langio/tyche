"""Dump one CSV row per fair_value / fair_value_no trade with features known at entry.

Lines are printed as `TRADE,<fields>` (CSV, not JSON: CI masks braces in logs).
Used to study what separates winning from losing fair-value trades.
"""
import argparse
import tempfile
from bisect import bisect_right
from pathlib import Path
from ..data.drive_sync import iter_markets
from ..data.historical import load_market_csv
from ..strategies.edge import FairValue, FairValueNo, Features
from .engine import backtest

COLUMNS = ["date", "market", "side", "pnl_settled", "pnl_mtm", "win", "elapsed", "left", "gap", "abs_gap",
           "sigma", "z", "implied", "edge", "ask", "bid", "spread", "ask_chg_10", "mid_chg_10", "mid_chg_30",
           "btc_chg_10", "btc_chg_30", "mid_range_30", "rows_10", "btc_age", "flips", "max_abs_gap",
           "mid_agrees_gap", "price_paid"]

def entry_features(rows, k, side):
    """Features from rows[:k] only (what the strategy saw when it decided)."""
    ts = [r.timestamp_ms for r in rows[:k]]
    last, t = k - 1, ts[k - 1]
    r = rows[last]
    x = Features().update(rows[:k])
    def back(sec):
        return max(bisect_right(ts, t - sec * 1000) - 1, 0)
    mid = lambda row: (row.bid + row.ask) / 2
    j10, j30 = back(10), back(30)
    window = [mid(q) for q in rows[j30:k]]
    age, j = 0.0, last
    while j > 0 and rows[j].btc_price == r.btc_price and (t - ts[j]) < 120_000:
        j -= 1
    age = (t - ts[j]) / 1000
    flips, sign, peak = 0, 0, 0.0
    for q in rows[:k:max(1, k // 300)]:
        g = q.btc_price - rows[0].btc_price
        peak = max(peak, abs(g))
        s = (g > 0) - (g < 0)
        if s and sign and s != sign:
            flips += 1
        sign = s or sign
    gap = r.btc_price - rows[0].btc_price
    mid_chg_10 = mid(r) - mid(rows[j10])
    return {"elapsed": x["elapsed"], "left": x["left"], "gap": gap, "abs_gap": abs(gap), "sigma": x["sigma"],
            "z": gap / (x["sigma"] * x["left"] ** 0.5) if x["sigma"] else 0, "implied": x["implied"],
            "edge": (x["implied"] - r.ask) if side == "yes" else (r.bid - x["implied"]),
            "ask": r.ask, "bid": r.bid, "spread": r.ask - r.bid, "ask_chg_10": r.ask - rows[j10].ask,
            "mid_chg_10": mid_chg_10, "mid_chg_30": mid(r) - mid(rows[j30]),
            "btc_chg_10": r.btc_price - rows[j10].btc_price, "btc_chg_30": r.btc_price - rows[j30].btc_price,
            "mid_range_30": max(window) - min(window), "rows_10": k - 1 - j10, "btc_age": age, "flips": flips,
            "max_abs_gap": peak, "mid_agrees_gap": int((mid_chg_10 > 0) == (gap > 0)),
            "price_paid": r.ask if side == "yes" else 1 - r.bid}

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder-id", required=True)
    parser.add_argument("--date", required=True)
    args = parser.parse_args()
    print("TRADEHDR," + ",".join(COLUMNS))
    for name, text in iter_markets(args.folder_id, args.date, 288):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "o.csv"
            path.write_text(text, encoding="utf-8")
            rows = load_market_csv(path)
        for side, strategy in (("yes", FairValue), ("no", FairValueNo)):
            log = []
            pnl = backtest(rows, strategy(), side=side, settle=True, log=log)
            if not log:
                continue
            mtm = backtest(rows, strategy(), side=side)
            f = entry_features(rows, log[0][0], side)
            row = {"date": args.date, "market": name, "side": side, "pnl_settled": round(pnl, 4),
                   "pnl_mtm": round(mtm, 4), "win": int(pnl > 0), **f}
            print("TRADE," + ",".join(f"{row[c]:.4f}" if isinstance(row[c], float) else str(row[c]) for c in COLUMNS))

if __name__ == "__main__":
    main()
