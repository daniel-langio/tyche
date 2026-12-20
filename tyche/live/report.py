"""Aggregate live paper-trading JSONL files into one row per strategy arm.

Usage: python -m tyche.live.report results/live/*.jsonl
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

def summarize(paths) -> dict:
    arms, markets = defaultdict(lambda: {"trades": 0, "wins": 0, "pnl": 0.0, "pnl_mtm": 0.0, "proxy": 0, "paid": 0.0}), 0
    for path in paths:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            if record["type"] == "market":
                markets += 1
            elif record["type"] == "trade":
                a = arms[record["arm"]]
                a["trades"] += 1
                a["wins"] += record["pnl"] > 0
                a["pnl"] += record["pnl"]
                a["pnl_mtm"] += record["pnl_mtm"]
                a["paid"] += record["entry"]
                a["proxy"] += bool(record["proxy_outcome"])
    return {"markets": markets, "arms": dict(arms)}

def render(summary: dict) -> str:
    lines = [f"{summary['markets']} markets observed", "%-26s %7s %9s %10s %10s %7s" % ("arm", "trades", "win", "pnl", "pnl_mtm", "proxy")]
    for name, a in sorted(summary["arms"].items(), key=lambda kv: -kv[1]["pnl"]):
        lines.append("%-26s %7d %8.0f%% %+10.2f %+10.2f %7d" % (
            name, a["trades"], 100 * a["wins"] / a["trades"], a["pnl"], a["pnl_mtm"], a["proxy"]))
    return "\n".join(lines)

if __name__ == "__main__":
    print(render(summarize(sys.argv[1:])))
