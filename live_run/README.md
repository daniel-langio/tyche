# live_run

Results of the scheduled live paper-trading workflow (`.github/workflows/live-paper.yml`).

- `runs/*.jsonl`: one file per workflow run, one JSON record per line (`start`, `market`, `trade`, `skip`, `end`).
- `SUMMARY.txt`: all runs combined, one row per strategy arm (trades, win rate, settled PnL, marked-to-market PnL, trades settled by the BTC proxy).

Paper trading only: one share per trade, fills at the next quote, no fees. Files here are written by CI.
