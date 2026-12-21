"""Render live_run/stats.json into the README between the LIVE_STATS markers.

Usage: python -m tyche.live.readme   (recomputes stats.json first)
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from .stats import compute

START, END = "<!-- LIVE_STATS_START -->", "<!-- LIVE_STATS_END -->"

def _when(ts) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d %H:%M UTC") if ts else "n/a"

def table(scope: dict) -> list[str]:
    lines = ["| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm, a in sorted(scope["arms"].items(), key=lambda kv: -kv[1]["pnl"]):
        lines.append(f"| `{arm}` | {a['markets_played']} | {a['trades']} | {a['wins']}/{a['markets_played']} "
                     f"({100 * a['wins'] / a['markets_played']:.0f}%) | {a['pnl']:+.2f} | {a['pnl_mtm']:+.2f} | "
                     f"{a['pnl_per_trade']:+.3f} | {a['max_drawdown']:.2f} | {a.get('missed_fills', 0)} |")
    return lines

def render(stats: dict) -> str:
    allt, last = stats["all_time"], stats["last_run"]
    if not allt["runs"]:
        return f"{START}\nNo live runs recorded yet.\n{END}"
    freq = stats["data_frequency"]
    out = [START, "",
           f"**{allt['runs']} runs, {allt['markets_observed']} markets observed** "
           f"({_when(allt['from'])} to {_when(allt['to'])}). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.", "",
           f"- **Data frequency:** target {freq['target_hz']:g} sample per second (one Polymarket order-book snapshot "
           f"and one BTC price per sample); measured {allt['measured_hz']:g} samples per second "
           f"({allt['samples_per_market']:g} samples per 5-minute market).",
           f"- **Decision frequency:** {stats['decision_frequency']['description']}, so roughly every second.",
           f"- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; "
           f"trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.", "",
           f"### All time ({allt['markets_observed']} markets, {allt['runs']} runs)", ""]
    out += table(allt) + ["", f"### Last run ({last['markets_observed']} markets, `{last['file']}`)", ""]
    out += table(last) + ["", f"Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.", END]
    return "\n".join(out)

def update_readme(readme: Path, stats: dict) -> None:
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise SystemExit(f"{readme} needs the {START} / {END} markers")
    block = render(stats)
    readme.write_text(re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S), encoding="utf-8")

def main() -> None:
    live_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "live_run")
    stats = compute(live_dir)
    (live_dir / "stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    update_readme(Path("README.md"), stats)
    print(f"README updated: {stats['all_time']['runs']} runs, {stats['all_time']['markets_observed']} markets")

if __name__ == "__main__":
    main()
