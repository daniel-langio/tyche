# live_run

Results of the scheduled live paper-trading workflow (`.github/workflows/live-paper.yml`).

- `runs/*.jsonl`: one file per workflow run, one JSON record per line (`start`, `market`, `trade`, `skip`, `end`).
- `stats.json`: all-time and last-run statistics per strategy arm, plus the data and decision frequency. The README tables are rendered from it by `python -m tyche.live.readme`.

Paper trading only: one share per trade, fills at the next quote, no fees. Files here are written by CI.
