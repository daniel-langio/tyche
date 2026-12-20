"""Account simulation and streak statistics for a list of settled one-share trades.

A trade buys `shares` at `price_paid` at `entry time = window start + elapsed` and settles at the
window end (`window start + 300`) for `price_paid + pnl_settled` per share. Trades are skipped when
cash cannot cover the purchase. Balance is realized equity (start + settled PnL); cash also
subtracts the stakes of open positions, so its low is the liquidity low.

Usage: python -m tyche.tools.trade_stats trades.csv --start 5 --shares 5 [--side yes|no] [--date 2026-11-04]
"""
import argparse
import csv

WINDOW = 300

def load_trades(path: str) -> list[dict]:
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({"date": r["date"], "side": r["side"], "window": int(r["market"].rsplit("-", 1)[-1]),
                         "elapsed": float(r["elapsed"]), "price": float(r["price_paid"]), "pnl": float(r["pnl_settled"])})
    return rows

def simulate(trades: list[dict], start: float = 5.0, shares: float = 1.0) -> dict:
    events = []
    for i, t in enumerate(trades):
        events.append((t["window"] + t["elapsed"], 1, i))      # buy
        events.append((t["window"] + WINDOW, 0, i))            # settle (before buys at the same second)
    events.sort()
    cash, balance, bought, skipped = start, start, set(), 0
    low_cash = low_balance = high_balance = peak = start
    drawdown = streak = longest_loss = win_streak = longest_win = 0
    wins = settled = 0
    for _, kind, i in events:
        t = trades[i]
        if kind == 1:
            cost = t["price"] * shares
            if cash + 1e-12 < cost:
                skipped += 1
                continue
            cash -= cost
            bought.add(i)
            low_cash = min(low_cash, cash)
        elif i in bought:
            cash += (t["price"] + t["pnl"]) * shares
            balance += t["pnl"] * shares
            settled += 1
            high_balance, low_balance = max(high_balance, balance), min(low_balance, balance)
            peak = max(peak, balance)
            drawdown = max(drawdown, peak - balance)
            if t["pnl"] > 0:
                wins += 1
                streak, win_streak = 0, win_streak + 1
                longest_win = max(longest_win, win_streak)
            else:
                streak, win_streak = streak + 1, 0
                longest_loss = max(longest_loss, streak)
    return {"trades": settled, "skipped_for_cash": skipped, "wins": wins,
            "win_rate": wins / settled if settled else 0.0, "start": start, "final": round(balance, 4),
            "pnl": round(balance - start, 4), "min_balance": round(low_balance, 4), "max_balance": round(high_balance, 4),
            "min_cash": round(low_cash, 4), "max_drawdown": round(drawdown, 4),
            "longest_losing_streak": longest_loss, "longest_winning_streak": longest_win}

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv")
    parser.add_argument("--start", type=float, default=5.0)
    parser.add_argument("--shares", type=float, default=1.0)
    parser.add_argument("--side")
    parser.add_argument("--date")
    args = parser.parse_args()
    trades = [t for t in load_trades(args.csv) if (not args.side or t["side"] == args.side) and (not args.date or t["date"] == args.date)]
    for key, value in simulate(trades, args.start, args.shares).items():
        print(f"{key:>24}: {value}")

if __name__ == "__main__":
    main()
