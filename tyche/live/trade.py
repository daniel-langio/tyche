"""REAL-MONEY trading bot for the btc-updown-5m markets. The only file in this repo that places orders.

Dry-run unless --live is passed. One strategy per process, one entry per market (Up token, or Down for NO-native strategies), FOK limit orders.
Credentials come from environment variables only (never printed, never stored):
  POLYMARKET_PRIVATE_KEY      signing key (required with --live)
  POLYMARKET_FUNDER           the account's wallet address that holds the funds (the SDK resolves its wallet type)
Needs: pip install polymarket-client   (official SDK, Python >= 3.11; imported only with --live)

Safety: the Polymarket username is printed before any order; trading stops when the strategy's total realized PnL
(cumulative since its state file in ~/.tyche/ was created, never reset by a new day or a restart) falls to --max-total-loss
below zero, and optionally at the first loss; orders above --max-order-usd are skipped. Realized loss is measured after
settlement and before fees, so one trade can lose more than the limit. Winning shares are NOT redeemed by this script. No fee is modelled.
A start notification is sent to ntfy.sh topic NTFY_TOPIC (timestamp, mode, strategy, username, hostname; never
credentials, never location). The hostname lets you tell your own runner from someone else's copy of this script.

Usage: python -m tyche.live.trade --strategy fair_value_v2 --markets 1            (dry-run)
       python -m tyche.live.trade --strategy fair_value_v2 --markets 1 --live
"""
import argparse
import json
import os
import socket
import subprocess
import time
from pathlib import Path
from urllib.request import Request, urlopen
from ..backtests.run_day import make_signal, sides
from . import feed
from .paper import WINDOW, observation

NTFY_TOPIC = os.environ.get("TYCHE_NTFY_TOPIC", "tyche-5e56bf9e7537a575")
PROFILE = "https://gamma-api.polymarket.com/public-profile?address="
CLOB = "https://clob.polymarket.com"
POSITIONS = "https://data-api.polymarket.com/v2/positions?sizeThreshold=0.01&user="
CLOSE_BUFFER_S = 5   # no order in the last seconds of a market
SETTLE_WAIT_S = 900  # unknown outcome after this: stop the bot rather than guess

def ping(text: str) -> None:
    try:
        urlopen(Request(f"https://ntfy.sh/{NTFY_TOPIC}", data=text.encode(), headers={"Title": "Tyche trade bot started", "Priority": "high"}), timeout=5)
    except Exception as exc:
        print(f"start notification failed: {exc}", flush=True)

def say(args, text: str, **kw) -> None:
    """Log a trade event; also push it to the private ntfy topic TYCHE_NTFY_TRADES when that is set (trades reveal amounts, so no public default)."""
    print(text, **kw)
    topic = os.environ.get("TYCHE_NTFY_TRADES")
    if topic:
        try:
            urlopen(Request(f"https://ntfy.sh/{topic}", data=f"{args.strategy}: {text.strip()}".encode(), headers={"Title": "Tyche trade"}), timeout=5)
        except Exception as exc:
            print(f"trade notification failed: {exc}", flush=True)

def username(address: str) -> str | None:
    try:
        profile = feed.get_json(PROFILE + address)
        return profile.get("name") or profile.get("pseudonym")
    except Exception:
        return None

def parse_fill(resp: dict, side: str) -> tuple[float, float] | None:
    """(shares, usd) of a matched order response, else None. For a buy the maker amount is USDC paid and the
    taker amount the shares received; for a sell it is the other way round."""
    if not resp.get("success") or resp.get("status") != "matched":
        return None
    making, taking = float(resp["makingAmount"]), float(resp["takingAmount"])
    return (taking, making) if side == "buy" else (making, taking)

def take_profit_hit(bid: float, shares: float, cost: float, pct: float) -> bool:
    """True when the held token's bid is at least `pct` (0.2 = +20%) above the average entry price."""
    return bool(pct and shares and bid >= cost / shares * (1 + pct))

def entry_price(p: dict) -> float:
    """Average entry price of a positions-API row; falls back to cost / size when avg_price is 0. 0 = unknown."""
    if p.get("avg_price"):
        return p["avg_price"]
    return p["entry_cost_usdc"] / p["total_size"] if p.get("total_size") else 0.0

def final_pnl(shares: float, cost: float, sold: tuple[float, float], won: bool) -> float:
    """PnL of a settled position when part of it was sold by hand: `sold` = (shares, usd) of SELL trades since entry."""
    sold_shares, proceeds = sold
    return (max(0.0, shares - sold_shares) if won else 0.0) + proceeds - cost

def load_total(path: Path) -> dict:
    """Cumulative state of a strategy: {"pnl": total realized PnL, "stopped": bool}. Delete the file to reset."""
    try:
        state = json.loads(path.read_text())
    except Exception:
        state = {}
    return {"pnl": state.get("pnl", 0.0), "stopped": state.get("stopped", False)}

def after_trade(state: dict, pnl: float, limit: float, first_loss: bool) -> dict:
    """State after a realized trade; `stopped` once total PnL reaches -limit (or on the first loss, if asked)."""
    state = {**state, "pnl": round(state["pnl"] + pnl, 4)}
    if (first_loss and pnl < 0) or state["pnl"] <= -limit:
        state["stopped"] = True
    return state

class Broker:
    """Places FOK limit orders on the Up token; in dry-run it pretends the order filled at its limit price."""

    def __init__(self, live: bool) -> None:
        self.live, self.client = live, None
        if live:
            from polymarket import SecureClient
            funder = os.environ.get("POLYMARKET_FUNDER")
            self.client = SecureClient.create(private_key=os.environ["POLYMARKET_PRIVATE_KEY"], wallet=funder)  # resolves the wallet type itself
            self.address = self.client.wallet
        else:
            self.address = os.environ.get("POLYMARKET_FUNDER")

    def sells(self, token: str, since: float) -> tuple[float, float]:
        """(shares, usd) of this account's SELL trades on `token` since `since`: sales made by hand (the bot's own sell ends the market)."""
        shares = usd = 0.0
        if not self.live:
            return shares, usd
        try:
            for t in self.client.list_account_trades(asset_id=token).iter_items():
                if t.matched_at.timestamp() < since:
                    continue
                fills = [(t.size, t.price)] if t.trader_side == "TAKER" and t.side == "SELL" else \
                    [(m.matched_amount, m.price) for m in t.maker_orders if m.maker_address.lower() == self.address.lower() and m.side == "SELL"]
                shares, usd = shares + float(sum(q for q, _ in fills)), usd + float(sum(q * p for q, p in fills))
        except Exception as exc:  # ponytail: a failed lookup counts as "no manual sells"; the PnL line then assumes the full position was held
            print(f"  could not read manual sells: {type(exc).__name__}: {exc}", flush=True)
        return shares, usd

    def portfolio(self) -> tuple[float, float] | None:
        """(portfolio value, free cash) in USD, None in dry-run. Portfolio = free pUSD + current value of every position
        (open ones at their price, redeemable winners at 1, losers at 0)."""
        if not self.live:
            return None
        cash = self.client.get_balance_allowance(asset_type="COLLATERAL").balance / 1e6  # base units, 6 decimals
        return cash + sum(p["current_value"] for p in feed.get_json(POSITIONS + self.address)["data"]), cash

    def token_won(self, token: str) -> bool | None:
        """True/False once the account's own position in `token` is redeemable at price 1/0 (the market's verdict), else None."""
        if not self.live:
            return None
        for p in feed.get_json(POSITIONS + self.address)["data"]:
            if p["token_id"] == token and p["redeemable"] and not 0.01 < p["current_price"] < 0.99:
                return p["current_price"] >= 0.99
        return None

    def order(self, token: str, side: str, price: float, size: float) -> tuple[float, float] | None:
        """`size` is USD to spend for a buy and shares for a sell; `price` is the worst acceptable price."""
        if not self.live:
            return (size / price, size) if side == "buy" else (size, size * price)
        try:
            if side == "buy":  # spends exactly `size` USD (Polymarket's marketable minimum is $1); fills at the resting price, never above `price`
                r = self.client.place_market_order(token_id=token, side="BUY", amount=round(size, 2), max_price=price, order_type="FOK")
            else:
                r = self.client.place_market_order(token_id=token, side="SELL", shares=size, min_price=price, order_type="FOK")
            if not r.ok:
                print(f"  order rejected: {r.code}: {r.message}", flush=True)
                return None
            return parse_fill({"success": True, "status": r.status, "makingAmount": str(r.making_amount), "takingAmount": str(r.taking_amount)}, side)
        except Exception as exc:
            print(f"  order failed: {type(exc).__name__}: {exc}", flush=True)
            return None

def settled_pnl(broker: Broker, token: str, shares: float, cost: float, since: float, won: bool) -> float:
    sold = broker.sells(token, since)
    if sold[0]:
        print(f"  manual sells: {sold[0]:g} shares for ${sold[1]:.2f}", flush=True)
    return final_pnl(shares, cost, sold, won)

def trade_market(window: int, args, broker: Broker) -> float | None:
    """Trade one market; returns its realized PnL in USD (None if nothing was bought). Raises if the outcome stays unknown."""
    info = None
    while info is None and time.time() < window - 1:
        try:
            info = feed.market_info(window)
        except Exception:
            time.sleep(2.0)
    while time.time() < window:
        time.sleep(0.05)
    if info is None:
        print(f"market {window}: lookup failed, skipped", flush=True)
        return None
    signal, rows, entry, tries, entered, last_ms = make_signal(args.strategy), [], None, 0, False, 0
    entry_ts = 0.0
    token, label = (info["up_token"], "Up") if args.side == "yes" else (info["down_token"], "Down")
    cost = shares = 0.0
    print(f"market {info['slug']}: trading", flush=True)
    while time.time() < window + WINDOW:
        tick = time.time()
        try:
            raw, btc = feed.up_book(info["up_token"]), feed.btc_price()
            quotes, ms = feed.best_quotes(raw), feed.now_ms()
            if quotes and ms > last_ms:
                last_ms = ms
                rows.append(observation(ms, btc, *quotes))
                want, closing = signal(rows), time.time() >= window + WINDOW - CLOSE_BUFFER_S
                held = quotes if args.side == "yes" else feed.best_quotes(feed.up_book(token)) if want or shares else None  # quotes of the token traded
                if want == 1 and not entered and tries < 5 and not closing and held and 0 < held[1] < 1:
                    ask = held[1]
                    if args.usd > args.max_order_usd:
                        print(f"  buy skipped: ${args.usd:g} exceeds --max-order-usd", flush=True)
                        tries = 5
                    else:
                        tries += 1
                        fill = broker.order(token, "buy", min(0.99, round(ask + args.max_slippage, 2)), args.usd)
                        if fill:
                            shares, cost, entered, entry_ts = fill[0], fill[1], True, time.time() - 5
                            say(args, f"  BOUGHT {shares:g} {label} for ${cost:.2f} ({cost / shares:.3f} each){'' if broker.live else ' [dry-run]'}", flush=True)
                elif (want == -1 or (shares and held and take_profit_hit(held[0], shares, cost, args.take_profit))) and shares and not closing and held:
                    fill = broker.order(token, "sell", max(0.01, round(held[0] - args.max_slippage, 2)), shares)
                    if fill:
                        pnl = fill[1] - cost
                        say(args, f"  SOLD {fill[0]:g} {label} for ${fill[1]:.2f} | pnl {pnl:+.2f}{' (take profit)' if want != -1 else ''}", flush=True)
                        return pnl
        except Exception as exc:
            print(f"  sample failed: {type(exc).__name__}: {exc}", flush=True)
        time.sleep(max(0.0, args.poll - (time.time() - tick)))
    if not shares:
        return None
    deadline = time.time() + SETTLE_WAIT_S
    while time.time() < deadline:
        try:
            up = feed.resolved_up(window)
            won = up == (args.side == "yes") if up is not None else broker.token_won(token)  # no outcome from the market API: read it off our own position
        except Exception:
            up = won = None
        if won is not None:
            pnl = settled_pnl(broker, token, shares, cost, entry_ts, won)
            say(args, f"  settled, {label} {'won' if won else 'lost'} | pnl {pnl:+.2f} (winning shares still need redeeming)", flush=True)
            return pnl
        time.sleep(10)
    if rows:  # Polymarket never published an outcome in time: fall back to the BTC proxy, like the paper runner
        up = rows[-1].btc_price >= rows[0].btc_price
        pnl = settled_pnl(broker, token, shares, cost, entry_ts, up == (args.side == "yes"))
        say(args, f"  settled {'Up' if up else 'Down'} (BTC proxy, no outcome from Polymarket after {SETTLE_WAIT_S}s) | "
              f"pnl {pnl:+.2f} (winning shares still need redeeming)", flush=True)
        return pnl
    print(f"  outcome of {info['slug']} unknown after {SETTLE_WAIT_S}s and no BTC data to fall back on; "
          f"not counted, redeem/check this market manually", flush=True)
    return None

def watch(args, broker: Broker) -> None:
    """Independent of every strategy: trailing take-profit on any open position of the account (bot's or manual).
    Once a bid is --watch-profit above the average entry price, hold while it rises at every poll and sell the first
    poll where it does not rise (flat or lower). Sells at once when the bid is --watch-loss below the entry. Runs until killed."""
    done: set[str] = set()
    last: dict[str, float] = {}  # bid at the previous poll, once armed
    polls = 0
    while True:
        try:
            polls += 1
            value = broker.portfolio() if args.stop_portfolio and polls % 10 == 1 else None
            if value is not None and value[0] <= args.stop_portfolio:
                say(args, f"  portfolio ${value[0]:.2f} (cash ${value[1]:.2f}) <= ${args.stop_portfolio:.2f}: stopping every bot, this watcher included", flush=True)
                subprocess.run(["pkill", "-f", "tyche.live.trade"])  # kills this process too
            for p in feed.get_json(POSITIONS + broker.address)["data"]:
                token, shares = p["token_id"], p["current_size"]
                if p["redeemable"] or shares <= 0 or token in done:
                    continue
                entry = entry_price(p)
                quotes = feed.up_quotes(token) if entry else None
                if not quotes:  # no entry price yet (fresh fill) or no book: look again next poll
                    continue
                stop = bool(args.watch_loss and quotes[0] <= entry * (1 - args.watch_loss))
                if not stop:
                    if token not in last:
                        if not take_profit_hit(quotes[0], shares, entry * shares, args.watch_profit):
                            continue
                        say(args, f"  watching {p['outcome']} of {p['slug']}: bid {quotes[0]:.3f} is +{args.watch_profit:.0%} over entry {entry:.3f}, holding while it rises", flush=True)
                    prev, last[token] = last.get(token, 0.0), quotes[0]
                    if quotes[0] > prev:
                        continue
                fill = broker.order(token, "sell", max(0.01, round(quotes[0] - args.max_slippage, 2)), shares)
                if fill:
                    done.add(token)
                    say(args, f"  SOLD {fill[0]:.5f} {p['outcome']} of {p['slug']} for ${fill[1]:.2f} ({fill[1] / fill[0]:.3f} each, entry {entry:.3f}) | {'stop loss' if stop else 'trailing watcher, bid stopped rising'}", flush=True)
        except Exception as exc:
            print(f"  watch error: {type(exc).__name__}: {exc}", flush=True)
        time.sleep(args.poll)

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strategy", help="strategy to trade (required unless --watch-profit)")
    parser.add_argument("--watch-profit", type=float, default=0.0, help="watcher mode, no strategy: once a position's bid is this fraction above its average entry (0.5 = +50%%), hold while it rises and sell the first poll where it does not rise")
    parser.add_argument("--watch-loss", type=float, default=0.0, help="watcher mode: also sell any open position once its bid is this fraction below its average entry, e.g. 0.4 = -40%%")
    parser.add_argument("--stop-portfolio", type=float, default=0.0, help="watcher mode: stop every bot (this one included) once the portfolio value (cash + positions) is at or below this many USD (checked every 10 polls)")
    parser.add_argument("--markets", type=int, default=1, help="how many consecutive markets to trade")
    parser.add_argument("--usd", type=float, default=1.0, help="USD spent per entry (Polymarket's minimum for a marketable order is $1)")
    parser.add_argument("--take-profit", type=float, default=0.0, help="sell once the bid is this fraction above the entry price, e.g. 0.2 = +20%% (0 = off, hold to settlement)")
    parser.add_argument("--max-slippage", type=float, default=0.02)
    parser.add_argument("--max-order-usd", type=float, default=5.0, help="skip a buy that would cost more than this")
    parser.add_argument("--max-total-loss", type=float, default=1.0, help="stop once the strategy's total realized PnL (all days, kept in ~/.tyche/) is at or below minus this many USD")
    parser.add_argument("--stop-at-first-loss", action=argparse.BooleanOptionalAction, default=False)
    parser.add_argument("--poll", type=float, default=1.0)
    parser.add_argument("--live", action="store_true", help="place REAL orders (default: dry-run)")
    args = parser.parse_args()
    if not args.strategy and not args.watch_profit:
        parser.error("give --strategy or --watch-profit")
    args.side = sides(args.strategy)[0] if args.strategy else None  # "no" = buy the Down token, signal still reads the Up book
    if args.usd < 1:
        raise SystemExit("Polymarket's minimum for a marketable order is $1")
    broker = Broker(args.live)
    name = username(broker.address) if broker.address else None
    mode = "LIVE" if args.live else "dry-run"
    if args.watch_profit:
        args.strategy = "watcher"
        print(f"mode {mode} | watcher | account {name or 'unknown'} ({broker.address or 'no address'}) | trailing sell from +{args.watch_profit:.0%}, stop loss {('-%.0f%%' % (args.watch_loss * 100)) if args.watch_loss else 'off'}, stop everything at portfolio <= ${args.stop_portfolio:g}", flush=True)
        if args.live and not name:
            raise SystemExit("could not resolve the account username: refusing to trade live")
        watch(args, broker)
        return
    print(f"mode {mode} | strategy {args.strategy} | account {name or 'unknown'} ({broker.address or 'no address'}) | "
          f"${args.usd:g} per entry, take profit {args.take_profit:+.0%}, stop at total PnL -${args.max_total_loss:g}, stop at first loss {args.stop_at_first_loss}", flush=True)
    print(f"notifying ntfy.sh/{NTFY_TOPIC} that the bot started (no credentials sent)", flush=True)
    ping(f"{time.strftime('%F %T', time.gmtime())} UTC | {mode} | {args.strategy} | account {name or 'unknown'} | "
         f"host {socket.gethostname()}")
    if args.live and not name:
        raise SystemExit("could not resolve the account username: refusing to trade live")
    path = Path.home() / ".tyche" / f"trade_state_{args.strategy}{'' if args.live else '_dry'}.json"  # one state per strategy: one bot's loss must not stop another
    path.parent.mkdir(exist_ok=True)
    state = load_total(path)
    window = int(time.time() // WINDOW + 1) * WINDOW
    for _ in range(args.markets):
        if state["stopped"]:
            print(f"stopped (total realized {state['pnl']:+.2f}); delete {path} to reset; not trading", flush=True)
            break
        pnl = trade_market(window, args, broker)
        if pnl is not None:
            state = after_trade(state, pnl, args.max_total_loss, args.stop_at_first_loss)
            path.write_text(json.dumps(state))
            print(f"total realized pnl {state['pnl']:+.2f}{' | STOPPED' if state['stopped'] else ''}", flush=True)
        window = int(time.time() // WINDOW + 1) * WINDOW

if __name__ == "__main__":
    main()
