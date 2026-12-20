"""Live paper trading: every strategy arm trades each 5-minute BTC Up/Down market on live quotes.

No orders are placed. Fills are simulated like the backtest engine: a signal computed on the
rows seen so far fills at the NEXT row (buy at the ask, sell at the bid; NO prices are mirrored:
NO ask = 1 - YES bid, NO bid = 1 - YES ask). A position still open when the market ends settles
at $1 or $0 once Polymarket reports the outcome (BTC first-vs-last price is the fallback).
One share per trade, no fees, top-of-book only.

Usage: python -m tyche.live.paper --minutes 350 --out results/live/run.jsonl
       python -m tyche.live.paper --window-start next-midnight --out results/live/midnight.jsonl   (one market)
"""
import argparse
import json
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from ..backtests.run_day import STRATEGIES, arm_name, make_signal, sides
from ..data.observations import Observation
from . import feed

WINDOW = 300
SETTLE_GRACE = 900  # seconds after a market ends before falling back to the BTC proxy

def timed(fn, *args):
    """Run a request and return (result, seconds). A failed request returns (None, seconds)."""
    start = time.perf_counter()
    try:
        value = fn(*args)
    except Exception:
        value = None
    return value, time.perf_counter() - start

def percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * (len(ordered) - 1) + 0.5))]

def summarize_latency(book: list, btc: list, arms_s: list, gaps: list, failures: int, attempts: int) -> dict:
    """Latency figures in seconds (arms in milliseconds): how fast the feeds answer, how long all
    strategy arms need per sample, and the real time between samples (the effective data frequency)."""
    r = lambda v, n=3: None if v is None else round(v, n)
    return {"book_median_s": r(percentile(book, .5)), "book_p95_s": r(percentile(book, .95)),
            "btc_median_s": r(percentile(btc, .5)), "btc_p95_s": r(percentile(btc, .95)),
            "arms_median_ms": r(None if not arms_s else percentile(arms_s, .5) * 1000, 2),
            "arms_p95_ms": r(None if not arms_s else percentile(arms_s, .95) * 1000, 2),
            "interval_median_s": r(percentile(gaps, .5)), "interval_p95_s": r(percentile(gaps, .95)),
            "samples": len(gaps) + 1 if gaps else len(arms_s), "failed_requests": failures, "requests": attempts}

def latency_line(latency: dict) -> str:
    return ("latency: book median %ss p95 %ss | BTC median %ss p95 %ss | all arms %s ms per sample | "
            "sample interval median %ss p95 %ss | %s samples, %s/%s requests failed") % (
        latency["book_median_s"], latency["book_p95_s"], latency["btc_median_s"], latency["btc_p95_s"],
        latency["arms_median_ms"], latency["interval_median_s"], latency["interval_p95_s"], latency["samples"],
        latency["failed_requests"], latency["requests"])

class LiveArm:
    """One strategy on one side for one market. Mirrors engine.backtest, one row at a time."""

    def __init__(self, name: str, side: str) -> None:
        self.name, self.side, self.label = name, side, arm_name(name, side)
        self.signal, self.rows, self.pending = make_signal(name), [], 0
        self.entry: float | None = None
        self.entry_ms: int | None = None
        self.trades: list[dict] = []
        self.error: str | None = None  # a failing strategy is switched off for this market, it never stops the run

    def _prices(self, row: Observation) -> tuple[float, float]:
        return (row.ask, row.bid) if self.side == "yes" else (1 - row.bid, 1 - row.ask)

    def on_row(self, row: Observation) -> None:
        if self.error:
            return
        try:
            self._on_row(row)
        except Exception as exc:
            self.error = f"{type(exc).__name__}: {exc}"

    def _on_row(self, row: Observation) -> None:
        buy, sell = self._prices(row)
        if self.pending == 1 and self.entry is None:
            self.entry, self.entry_ms = buy, row.timestamp_ms
        elif self.pending == -1 and self.entry is not None:
            self.trades.append({"entry": self.entry, "exit": sell, "exit_kind": "signal", "pnl": sell - self.entry,
                                "pnl_mtm": sell - self.entry, "entry_ms": self.entry_ms, "exit_ms": row.timestamp_ms})
            self.entry = None
        self.rows.append(row)
        self.pending = self.signal(self.rows)
        if self.pending not in (-1, 0, 1):
            raise ValueError("Signal must be -1, 0 or 1")

    def settle(self, up: bool) -> None:
        if self.entry is None or not self.rows:
            return
        payout = 1.0 if up == (self.side == "yes") else 0.0
        mtm = self._prices(self.rows[-1])[1]
        self.trades.append({"entry": self.entry, "exit": payout, "exit_kind": "settle", "pnl": payout - self.entry,
                            "pnl_mtm": mtm - self.entry, "entry_ms": self.entry_ms, "exit_ms": self.rows[-1].timestamp_ms})
        self.entry = None

def make_arms() -> list[LiveArm]:
    return [LiveArm(name, side) for name in STRATEGIES for side in sides(name)]

def observation(ms: int, btc: float, bid: float, ask: float) -> Observation:
    return Observation(timestamp_ms=ms, btc_price=btc, market_probability=(bid + ask) / 2, bid=bid, ask=ask)

def write(out: Path, record: dict) -> None:
    with out.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, separators=(",", ":")) + "\n")

def run_market(window_start: int, out: Path, pool: ThreadPoolExecutor, poll: float = 1.0,
               info: dict | None = None) -> dict | None:
    """Sample one market from its open (or from now, if it is already open) to its close and feed every arm.

    Returns settlement state. `joined_at_s` is how many seconds after the open the first sample was taken:
    strategies measure time and the opening BTC price from their first row, so a late join shifts them."""
    if info is None:
        try:
            info = feed.market_info(window_start)
        except Exception as exc:
            write(out, {"type": "skip", "window": window_start, "reason": f"lookup failed: {exc}"})
            return None
    arms, first_btc, last_btc, rows, last_ms = make_arms(), None, None, 0, 0
    book_s, btc_s, arms_s, gaps, failures, attempts, last_t = [], [], [], [], 0, 0, None
    joined_at = max(0.0, time.time() - window_start)
    print(f"market {info['slug']}: sampling, joined {joined_at:.1f}s after the open", flush=True)
    while time.time() < window_start + WINDOW:
        tick = time.time()
        quotes_f = pool.submit(timed, feed.up_quotes, info["up_token"])
        btc_f = pool.submit(timed, feed.btc_price)
        (quotes, dq), (btc, db) = quotes_f.result(), btc_f.result()
        attempts += 2
        book_s.append(dq); btc_s.append(db)
        failures += (quotes is None) + (btc is None)
        ms = feed.now_ms()
        row = None
        if quotes and btc and ms > last_ms:
            try:
                row = observation(ms, btc, *quotes)
            except ValueError:  # an odd quote that fails validation costs one sample
                failures += 1
        if row is not None:
            first_btc = first_btc if first_btc is not None else btc
            last_btc, last_ms, rows = btc, ms, rows + 1
            begin = time.perf_counter()
            for arm in arms:
                arm.on_row(row)
            arms_s.append(time.perf_counter() - begin)
            if last_t is not None:
                gaps.append(tick - last_t)
            last_t = tick
            if rows % 30 == 0:
                print(f"  +{time.time() - window_start:5.0f}s samples={rows} book={dq:.2f}s btc={db:.2f}s "
                      f"arms={arms_s[-1] * 1000:.1f}ms yes={quotes[0]:.2f}/{quotes[1]:.2f}", flush=True)
        time.sleep(max(0.0, poll - (time.time() - tick)))
    latency = summarize_latency(book_s, btc_s, arms_s, gaps, failures, attempts)
    print(latency_line(latency), flush=True)
    return {"window": window_start, "slug": info["slug"], "arms": arms, "first_btc": first_btc,
            "last_btc": last_btc, "rows": rows, "latency": latency, "joined_at_s": round(joined_at, 1)}

SESSION = {"total": 0.0, "markets": 0}  # running totals for this job, shown in the settlement line

def money(x: float) -> str:
    return f"{'+' if x >= 0 else '-'}${abs(x):.2f}"

def settlement_line(slug: str, up: bool, proxy: bool, pnl_by_arm: dict, trades: int, job_total: float) -> str:
    head = f"settled {slug} {'Up' if up else 'Down'} ({'BTC proxy' if proxy else 'Polymarket'})"
    if not pnl_by_arm:
        return f"{head} | no arm traded | job total {money(job_total)}"
    best, worst = max(pnl_by_arm, key=pnl_by_arm.get), min(pnl_by_arm, key=pnl_by_arm.get)
    return (f"{head} | {len(pnl_by_arm)} arms traded, {trades} trades | market total {money(sum(pnl_by_arm.values()))} | "
            f"best {best} {money(pnl_by_arm[best])} | worst {worst} {money(pnl_by_arm[worst])} | job total {money(job_total)}")

def finish(state: dict, up: bool, proxy: bool, out: Path) -> None:
    pnl_by_arm, trades = {}, 0
    for arm in state["arms"]:
        if arm.error:
            write(out, {"type": "arm_error", "arm": arm.label, "market": state["slug"], "error": arm.error})
        arm.settle(up)
        for trade in arm.trades:
            write(out, {"type": "trade", "arm": arm.label, "strategy": arm.name, "side": arm.side,
                        "market": state["slug"], "window": state["window"], "proxy_outcome": proxy, **trade})
        if arm.trades:
            pnl_by_arm[arm.label] = round(sum(t["pnl"] for t in arm.trades), 4)
            trades += len(arm.trades)
    total = round(sum(pnl_by_arm.values()), 4)
    SESSION["total"] += total
    SESSION["markets"] += 1
    write(out, {"type": "market", "market": state["slug"], "window": state["window"], "rows": state["rows"],
                "up": up, "proxy_outcome": proxy, "first_btc": state["first_btc"], "last_btc": state["last_btc"],
                "latency": state.get("latency"), "joined_at_s": state.get("joined_at_s"),
                "pnl_total": total, "pnl_by_arm": pnl_by_arm, "trades": trades})
    print(settlement_line(state["slug"], up, proxy, pnl_by_arm, trades, SESSION["total"]), flush=True)

def settle_pending(pending: list, out: Path, force: bool = False) -> list:
    still = []
    for state in pending:
        try:
            up = feed.resolved_up(state["window"])
        except Exception:
            up = None
        overdue = time.time() > state["window"] + WINDOW + SETTLE_GRACE
        if up is not None:
            finish(state, up, False, out)
        elif (overdue or force) and state["first_btc"] is not None:
            finish(state, state["last_btc"] >= state["first_btc"], True, out)
        elif overdue or force:
            write(out, {"type": "skip", "window": state["window"], "reason": "no data"})
        else:
            still.append(state)
    return still

def next_utc_midnight(now: float) -> int:
    """Unix time of the next 00:00 UTC strictly after `now` (a market window start: 300 divides 86400)."""
    return int(now // 86400 + 1) * 86400

def parse_window(text: str, now: float) -> int:
    """'next-midnight' (00:00 UTC), a unix time, or an ISO time with offset such as 2026-12-21T00:00:00+03:00."""
    if text == "next-midnight":
        return next_utc_midnight(now)
    if text == "next":  # the next 5-minute market: at most 5 minutes away, found with modulo, not a fixed clock time
        return int(now // WINDOW + 1) * WINDOW
    if text == "now":  # the market that is open right now
        return int(now // WINDOW) * WINDOW
    if text.isdigit():
        window = int(text)
    else:
        window = int(datetime.fromisoformat(text).timestamp())
    if window % WINDOW:
        raise SystemExit(f"{text} is not on a 5-minute boundary")
    return window

def drain(pending: list, out: Path) -> None:
    """Wait for Polymarket to publish outcomes (BTC proxy after the grace period), then close the books."""
    deadline = time.time() + SETTLE_GRACE
    while pending and time.time() < deadline:
        time.sleep(10)
        pending = settle_pending(pending, out)
    settle_pending(pending, out, force=True)

WARMUP_SECONDS = 30
MIN_LEAD = 20  # a job that starts later than this before the open takes the next market instead

def warm_up(window: int, out: Path, pool: ThreadPoolExecutor) -> dict | None:
    """Before the open: look the market up and sample the feeds so the first row at the open is not the
    first request ever made. Warm-up samples are recorded for latency only; no strategy sees them."""
    info = None
    while info is None and time.time() < window - 1:
        try:
            info = feed.market_info(window)
        except Exception:
            time.sleep(2.0)
    latencies, failures = [], 0
    while info and time.time() < window - 1:
        tick = time.time()
        try:
            quotes_f, btc_f = pool.submit(feed.up_quotes, info["up_token"]), pool.submit(feed.btc_price)
            quotes, btc = quotes_f.result(), btc_f.result()
            latencies.append(time.time() - tick)
            failures += not (quotes and btc)
        except Exception:
            failures += 1
        time.sleep(max(0.0, min(1.0 - (time.time() - tick), window - 1 - time.time())))
    latencies.sort()
    write(out, {"type": "warmup", "window": window, "samples": len(latencies), "failures": failures,
                "median_latency_s": round(latencies[len(latencies) // 2], 3) if latencies else None})
    return info

def run_one_window(window: int, out: Path, poll: float = 1.0, late: str = "next") -> None:
    """Paper trade exactly one market, the one opening at `window`, then settle it.

    The feeds are looked up and sampled during the last WARMUP_SECONDS before the open; the strategy arms
    only start at the open. If too little time is left (late start), late="next" takes the next market and
    late="fail" exits."""
    out.parent.mkdir(parents=True, exist_ok=True)
    joining = window <= time.time() < window + WINDOW - 30 and late == "join"
    if joining:
        print(f"market {window} is already open ({time.time() - window:.0f}s in): joining now", flush=True)
    elif window - time.time() < MIN_LEAD:
        if late == "fail":
            raise SystemExit(f"market {window} opens in {window - time.time():.0f}s; too late to prepare")
        while window - time.time() < MIN_LEAD:
            window += WINDOW
        print(f"late start: taking the next market, opening at {window}", flush=True)
    write(out, {"type": "start", "ts": time.time(), "strategies": len(STRATEGIES), "arms": len(make_arms()), "minutes": 0, "window": window})
    with ThreadPoolExecutor(max_workers=2) as pool:
        if joining:
            try:
                info = feed.market_info(window)
            except Exception:
                info = None
        else:
            while time.time() < window - WARMUP_SECONDS:
                time.sleep(min(2.0, max(0.0, window - WARMUP_SECONDS - time.time())))
            info = warm_up(window, out, pool)
            while time.time() < window:
                time.sleep(0.05)
        state = run_market(window, out, pool, poll, info) if info else None
        if not info:
            write(out, {"type": "skip", "window": window, "reason": "lookup failed during warm-up"})
        drain([state] if state else [], out)
    write(out, {"type": "end", "ts": time.time()})

def run(minutes: float, out: Path, poll: float = 1.0) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    end, pending = time.time() + minutes * 60, []
    write(out, {"type": "start", "ts": time.time(), "strategies": len(STRATEGIES), "arms": len(make_arms()), "minutes": minutes})
    with ThreadPoolExecutor(max_workers=2) as pool:
        while True:
            window = int(time.time() // WINDOW + 1) * WINDOW  # next full market
            if window + WINDOW > end:
                break
            while time.time() < window:  # wait for the open, settling earlier markets meanwhile
                pending = settle_pending(pending, out)
                time.sleep(min(2.0, max(0.0, window - time.time())))
            state = run_market(window, out, pool, poll)
            if state:
                pending.append(state)
            pending = settle_pending(pending, out)
        drain(pending, out)
    write(out, {"type": "end", "ts": time.time()})

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minutes", type=float, default=350)
    parser.add_argument("--out", type=Path, default=Path("results/live/run.jsonl"))
    parser.add_argument("--poll", type=float, default=1.0)
    parser.add_argument("--settle-wait", type=float, default=900, help="seconds to wait for Polymarket to publish an outcome before using the BTC proxy")
    parser.add_argument("--late", choices=["next", "fail", "join"], default="next", help="with --window-start: if the market is already open or opens too soon, trade the next one, fail, or join the open one now")
    parser.add_argument("--window-start", help="ONE market to trade: 'next-midnight' (00:00 UTC), a unix time, or an ISO time with offset")
    args = parser.parse_args()
    globals()["SETTLE_GRACE"] = args.settle_wait
    if args.window_start:
        window = parse_window(args.window_start, time.time())
        print(f"trading only the market opening at {window} ({time.strftime('%F %T', time.gmtime(window))} UTC)", flush=True)
        run_one_window(window, args.out, args.poll, args.late)
    else:
        run(args.minutes, args.out, args.poll)

if __name__ == "__main__":
    main()
