# Code map and strategy rules

## Code map
- `tyche/data/observations.py`: `Observation(timestamp_ms, btc_price, market_probability, bid, ask)`, validated.
- `tyche/backtests/engine.py`: `backtest(rows, signal, fee, side, settle, log)`. The signal is computed on `rows[:i]` and **fills at row i** (the next quote). `side="no"` trades the NO token. `settle=True` pays an open position $1/$0. `log` collects `(entry_index, exit_index, pnl)`.
- `tyche/backtests/run_day.py`: the registry. `STRATEGIES` maps names to a function or a class (classes are stateful and get a fresh instance per market via `make_signal`). `NATIVE_SIDE` lists strategies that choose their own side. Others also run as `<name>_inverse` on NO. `sides()` and `arm_name()` derive the arms.
- `tyche/strategies/`: `momentum`, `mean_reversion`, `trend_following`, `early_stable`, `dip_bump`, and `edge.py` (BTC-gap strategies: `Features`, fair value v1/v2/v3/v4 (v4 = v3 plus a +0.20 take-profit and a 3:30 time stop), late lock-in, edge-gated, vol breakout, cheap reversal).
- `tyche/backtests/stream_day.py` (all strategies on a Drive day, one market at a time), `mixed.py`/`mixed_day.py` (walk-forward mixed strategy), `trade_features.py` and `export_example.py` (analysis dumps).
- `tyche/data/drive_sync.py` (stream markets from Drive, normalizing raw files), `normalize.py`, `gdrive.py`.
- `tyche/live/`: `feed.py` (public APIs), `paper.py` (runner), `stats.py`, `readme.py`, `report.py`.
- `tyche/tools/ci_logs.py`: parse CI logs.
- `live_run/`: committed outputs of the scheduled live runs (`runs/*.jsonl`, `stats.json`).

## Strategy rules
- A strategy is a callable `signal(rows) -> -1 | 0 | 1`: 1 enter or hold, -1 exit, 0 wait. It is called once per new row with the growing prefix.
- Stateful strategies are classes with `__call__`. Do not share an instance across markets. Keep per-row work O(1): use incremental state (see `edge.Features`); never rescan the whole history each tick (the old `trend_following` did and was ~20x slower).
- Use only information available at the decision tick. Anything computed from later rows is allowed only in analysis columns marked post-entry.
- Strategies that hold to settlement never return -1. The engine closes or settles them at the end.
- New strategy checklist: implement, add 3 to 6 focused tests (entry, exit, a case it must skip, the NO twin), register in `run_day.py`, then confirm `tests/test_live.py::test_live_arms_match_the_backtest_engine_exactly` still passes (it checks every arm against the engine).
- Naming: native-NO twins end in `_no`; inverses are generated, not coded.
