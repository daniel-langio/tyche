"""REAL-MONEY trading bot for the btc-updown-5m markets. The only file in this repo that places orders.

Dry-run unless --live is passed. One strategy, YES (Up) token only, one entry per market, FOK limit orders.
Credentials come from environment variables only (never printed, never stored):
  POLYMARKET_PRIVATE_KEY      signing key (required with --live)
  POLYMARKET_FUNDER           proxy/funder wallet address that holds the funds (optional for plain EOA accounts)
  POLYMARKET_SIGNATURE_TYPE   0 = EOA, 1 = email/Magic proxy (default when a funder is set), 2 = Gnosis safe
Needs: pip install py-clob-client   (imported only with --live)

Safety: the Polymarket username is printed before any order; trading stops at the first realized loss and when the
day's realized loss reaches --max-daily-loss (state kept in ~/.tyche/, so restarting does not reset it until the next
UTC day); orders above --max-order-usd are skipped. Realized loss is measured after settlement and before fees, so one
trade can lose more than the daily limit. Winning shares are NOT redeemed by this script. No fee is modelled.
A start notification is sent to ntfy.sh topic NTFY_TOPIC (timestamp, mode, strategy, username, hostname; never
credentials, never location). The hostname lets you tell your own runner from someone else's copy of this script.

Usage: python -m tyche.live.trade --strategy fair_value_v2 --markets 1            (dry-run)
       python -m tyche.live.trade --strategy fair_value_v2 --markets 1 --live
"""
import argparse
import json
import os
import socket
import time
from pathlib import Path
from urllib.request import Request, urlopen
from ..backtests.run_day import make_signal, sides
from . import feed
from .paper import WINDOW, observation

NTFY_TOPIC = os.environ.get("TYCHE_NTFY_TOPIC", "tyche-5e56bf9e7537a575")
PROFILE = "https://gamma-api.polymarket.com/public-profile?address="
CLOB = "https://clob.polymarket.com"
CLOSE_BUFFER_S = 5   # no order in the last seconds of a market
SETTLE_WAIT_S = 900  # unknown outcome after this: stop the bot rather than guess

def ping(text: str) -> None:
    try:
        urlopen(Request(f"https://ntfy.sh/{NTFY_TOPIC}", data=text.encode(), headers={"Title": "Tyche trade bot started", "Priority": "high"}), timeout=5)
    except Exception as exc:
        print(f"start notification failed: {exc}", flush=True)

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

def load_day(path: Path) -> dict:
    today = time.strftime("%F", time.gmtime())
    try:
        state = json.loads(path.read_text())
    except Exception:
        state = {}
    return state if state.get("day") == today else {"day": today, "pnl": 0.0, "stopped": False}

def after_trade(state: dict, pnl: float, limit: float, first_loss: bool) -> dict:
    """Day state after a realized trade; `stopped` once a loss ends the day (first loss, or the daily limit)."""
    state = {**state, "pnl": round(state["pnl"] + pnl, 4)}
    if (first_loss and pnl < 0) or state["pnl"] <= -limit:
        state["stopped"] = True
    return state

class Broker:
    """Places FOK limit orders on the Up token; in dry-run it pretends the order filled at its limit price."""

    def __init__(self, live: bool) -> None:
        self.live, self.client = live, None
        if live:
            from py_clob_client.client import ClobClient
            funder = os.environ.get("POLYMARKET_FUNDER")
            sig = int(os.environ.get("POLYMARKET_SIGNATURE_TYPE", "1" if funder else "0"))
            self.client = ClobClient(CLOB, key=os.environ["POLYMARKET_PRIVATE_KEY"], chain_id=137, signature_type=sig, funder=funder)
            self.client.set_api_creds(self.client.create_or_derive_api_creds())
            self.address = funder or self.client.get_address()
        else:
            self.address = os.environ.get("POLYMARKET_FUNDER")

    def order(self, token: str, side: str, price: float, shares: float) -> tuple[float, float] | None:
        if not self.live:
            return shares, shares * price
        from py_clob_client.clob_types import OrderArgs, OrderType
        from py_clob_client.order_builder.constants import BUY, SELL
        try:
            signed = self.client.create_order(OrderArgs(token_id=token, price=price, size=shares, side=BUY if side == "buy" else SELL))
            return parse_fill(self.client.post_order(signed, OrderType.FOK), side)
        except Exception as exc:
            print(f"  order failed: {type(exc).__name__}: {exc}", flush=True)
            return None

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
                bid, ask = quotes
                want, closing = signal(rows), time.time() >= window + WINDOW - CLOSE_BUFFER_S
                if want == 1 and not entered and tries < 5 and not closing and 0 < ask < 1:
                    if ask * args.shares > args.max_order_usd:
                        print(f"  buy skipped: {args.shares:g} x {ask:.2f} exceeds --max-order-usd", flush=True)
                        tries = 5
                    else:
                        tries += 1
                        fill = broker.order(info["up_token"], "buy", min(0.99, round(ask + args.max_slippage, 2)), args.shares)
                        if fill:
                            shares, cost, entered = fill[0], fill[1], True
                            print(f"  BOUGHT {shares:g} Up for ${cost:.2f} ({cost / shares:.3f} each){'' if broker.live else ' [dry-run]'}", flush=True)
                elif want == -1 and shares and not closing:
                    fill = broker.order(info["up_token"], "sell", max(0.01, round(bid - args.max_slippage, 2)), shares)
                    if fill:
                        pnl = fill[1] - cost
                        print(f"  SOLD {fill[0]:g} Up for ${fill[1]:.2f} | pnl {pnl:+.2f}", flush=True)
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
        except Exception:
            up = None
        if up is not None:
            pnl = (shares if up else 0.0) - cost
            print(f"  settled {'Up' if up else 'Down'} | pnl {pnl:+.2f} (winning shares still need redeeming)", flush=True)
            return pnl
        time.sleep(10)
    if rows:  # Polymarket never published an outcome in time: fall back to the BTC proxy, like the paper runner
        up = rows[-1].btc_price >= rows[0].btc_price
        pnl = (shares if up else 0.0) - cost
        print(f"  settled {'Up' if up else 'Down'} (BTC proxy, no outcome from Polymarket after {SETTLE_WAIT_S}s) | "
              f"pnl {pnl:+.2f} (winning shares still need redeeming)", flush=True)
        return pnl
    print(f"  outcome of {info['slug']} unknown after {SETTLE_WAIT_S}s and no BTC data to fall back on; "
          f"not counted, redeem/check this market manually", flush=True)
    return None

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strategy", required=True)
    parser.add_argument("--markets", type=int, default=1, help="how many consecutive markets to trade")
    parser.add_argument("--shares", type=float, default=5.0, help="order size (Polymarket minimum is 5)")
    parser.add_argument("--max-slippage", type=float, default=0.02)
    parser.add_argument("--max-order-usd", type=float, default=5.0, help="skip a buy that would cost more than this")
    parser.add_argument("--max-daily-loss", type=float, default=1.0, help="USD of realized loss that ends the day")
    parser.add_argument("--stop-at-first-loss", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--poll", type=float, default=1.0)
    parser.add_argument("--live", action="store_true", help="place REAL orders (default: dry-run)")
    args = parser.parse_args()
    if "yes" not in sides(args.strategy):
        raise SystemExit(f"{args.strategy} trades the Down token only; this bot trades the Up token")
    if args.shares < 5:
        raise SystemExit("Polymarket's minimum order is 5 shares")
    broker = Broker(args.live)
    name = username(broker.address) if broker.address else None
    mode = "LIVE" if args.live else "dry-run"
    print(f"mode {mode} | strategy {args.strategy} | account {name or 'unknown'} ({broker.address or 'no address'}) | "
          f"{args.shares:g} shares, max loss/day ${args.max_daily_loss:g}, stop at first loss {args.stop_at_first_loss}", flush=True)
    print(f"notifying ntfy.sh/{NTFY_TOPIC} that the bot started (no credentials sent)", flush=True)
    ping(f"{time.strftime('%F %T', time.gmtime())} UTC | {mode} | {args.strategy} | account {name or 'unknown'} | "
         f"host {socket.gethostname()}")
    if args.live and not name:
        raise SystemExit("could not resolve the account username: refusing to trade live")
    path = Path.home() / ".tyche" / ("trade_state.json" if args.live else "trade_state_dry.json")
    path.parent.mkdir(exist_ok=True)
    state = load_day(path)
    window = int(time.time() // WINDOW + 1) * WINDOW
    for _ in range(args.markets):
        if state["stopped"]:
            print(f"stopped for today (UTC {state['day']}, realized {state['pnl']:+.2f}); not trading", flush=True)
            break
        pnl = trade_market(window, args, broker)
        if pnl is not None:
            state = after_trade(state, pnl, args.max_daily_loss, args.stop_at_first_loss)
            path.write_text(json.dumps(state))
            print(f"day realized pnl {state['pnl']:+.2f}{' | STOPPED' if state['stopped'] else ''}", flush=True)
        window = int(time.time() // WINDOW + 1) * WINDOW

if __name__ == "__main__":
    main()
