"""Fetch and parse GitHub Actions job logs produced by this repo's workflows.

Reusable instead of ad-hoc shell: download a run's job logs with the `gh` CLI, clean them
(timestamps, BOM, CR, ANSI escapes), and extract the structured lines our tools print.

Formats parsed
  - strategy summaries (stream_day / full-day-runs):
      `fair_value: 262 markets; mtm 2.86; settled 24.58; wins 91/204 (settled 112/204) of 262`
  - trade rows (tyche.backtests.trade_features): `TRADEHDR,<columns>` then `TRADE,<values>`
  - example markets (tyche.backtests.export_example): `EXAMPLE_JSON::{...}`

GitHub masks any text equal to a secret, and our Google service-account secret contains
braces, so `{` and `}` appear as `***` in logs. Printers should prefer CSV; `unmask_braces`
restores JSON when they cannot.

Usage (needs `gh auth login`):
  python -m tyche.tools.ci_logs summary <run_id> [--repo owner/name]
  python -m tyche.tools.ci_logs trades  <run_id> out.csv
  python -m tyche.tools.ci_logs examples <run_id> out.json
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = "daniel-langio/tyche"
_NOISE = re.compile(r"^\d{4}-\d\d-\d\dT[\d:.]+Z ")
_ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
SUMMARY = re.compile(
    r"^(?P<name>[a-z_0-9]+): (?P<markets>\d+) markets; mtm (?P<mtm>-?[\d.]+); settled (?P<settled>-?[\d.]+); "
    r"wins (?P<mtm_wins>\d+)/(?P<mtm_played>\d+) \(settled (?P<wins>\d+)/(?P<played>\d+)\)(?: of (?P<tested>\d+))?")

def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout

def clean(text: str) -> list[str]:
    """Log text -> lines without the timestamp prefix, BOM, carriage returns or ANSI codes."""
    lines = []
    for raw in text.splitlines():
        line = _ANSI.sub("", raw.replace("﻿", "").replace("\r", ""))
        lines.append(_NOISE.sub("", line))
    return lines

def job_logs(run_id: str, repo: str = REPO) -> dict[str, list[str]]:
    """{job name (with id): cleaned log lines} for every job of a run."""
    jobs = json.loads(gh("api", f"repos/{repo}/actions/runs/{run_id}/jobs"))["jobs"]
    return {f"{job['name']} #{job['id']}": clean(gh("api", "--allow-escape-sequences",
                                                   f"repos/{repo}/actions/jobs/{job['id']}/logs")) for job in jobs}

def parse_summaries(lines: list[str]) -> list[dict]:
    out = []
    for line in lines:
        m = SUMMARY.match(line.strip())
        if m:
            d = m.groupdict()
            out.append({"name": d["name"], "markets": int(d["markets"]), "mtm": float(d["mtm"]),
                        "settled": float(d["settled"]), "wins": int(d["wins"]), "played": int(d["played"]),
                        "mtm_wins": int(d["mtm_wins"]), "tested": int(d["tested"] or d["markets"])})
    return out

def parse_trades(lines: list[str]) -> list[dict]:
    """Rows printed by trade_features: numeric columns become floats."""
    header, rows = None, []
    for line in lines:
        if line.startswith("TRADEHDR,"):
            header = line.split(",")[1:]
        elif line.startswith("TRADE,") and header:
            values = next(csv.reader([line[len("TRADE,"):]]))
            row = dict(zip(header, values))
            for key, value in row.items():
                if key not in ("date", "market", "side"):
                    row[key] = float(value)
            rows.append(row)
    return rows

def unmask_braces(text: str) -> str:
    """Restore JSON braces masked as `***`: it opens an object after start, ':', '[' or ',', else closes one."""
    out, i = [], 0
    while i < len(text):
        if text.startswith("***", i):
            out.append("{" if not out or out[-1] in ":[," else "}")
            i += 3
        else:
            out.append(text[i])
            i += 1
    return "".join(out)

def parse_examples(lines: list[str]) -> list[dict]:
    return [json.loads(unmask_braces(line.split("EXAMPLE_JSON::", 1)[1]))
            for line in lines if "EXAMPLE_JSON::" in line]

def summary_table(per_job: dict[str, list[dict]]) -> str:
    rows = ["%-34s %-24s %8s %9s %9s %9s" % ("job", "strategy", "markets", "settled", "mtm", "wins/played")]
    for job, items in per_job.items():
        for s in items:
            rows.append("%-34s %-24s %8d %+9.2f %+9.2f %5d/%-4d" % (job[:34], s["name"], s["markets"], s["settled"], s["mtm"], s["wins"], s["played"]))
    return "\n".join(rows)

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["summary", "trades", "examples"])
    parser.add_argument("run_id")
    parser.add_argument("out", nargs="?")
    parser.add_argument("--repo", default=REPO)
    args = parser.parse_args()
    logs = job_logs(args.run_id, args.repo)
    if args.command == "summary":
        print(summary_table({job: parse_summaries(lines) for job, lines in logs.items()}))
        return
    if args.command == "trades":
        rows = [r for lines in logs.values() for r in parse_trades(lines)]
        if not rows or not args.out:
            sys.exit("no TRADE rows found or no output path given")
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(f"{len(rows)} trades -> {args.out}")
        return
    examples = [e for lines in logs.values() for e in parse_examples(lines)]
    if not args.out:
        sys.exit("give an output path")
    Path(args.out).write_text(json.dumps(examples, separators=(",", ":")), encoding="utf-8")
    print(f"{len(examples)} examples -> {args.out}")

if __name__ == "__main__":
    main()
