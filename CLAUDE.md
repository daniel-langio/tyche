# Tyche: instructions for AI assistants

Research-only backtester and live paper trader for Polymarket "Bitcoin Up or Down" 5-minute markets.
Full rules and background: [doc/ai_helper/](doc/ai_helper/README.md). Read it before changing strategies, the engine, CI or `live_run/`.

## Must-follow rules
- **Paper trading only, except `tyche/live/trade.py`.** That one file may place real orders (dry-run unless `--live`, keys from env vars only). Everywhere else never add code that places orders, signs transactions or reads wallet or trading keys; the live paper runner reads public prices only. Never run `trade.py --live` or handle real credentials without the user explicitly asking in that turn.
- **No look-ahead.** A signal may use only rows up to the decision tick. Post-entry information is for explaining results, never for rules.
- **No fabricated data.** Never interpolate, forward-fill quotes or invent prices. Missing data is reported as missing.
- **The repo is public.** Never commit secrets, keys, credentials, Drive IDs, raw market data or personal data. Secrets live in GitHub secrets only.
- **CI is the source of truth.** Push the branch and read `gh pr checks`. **Never run the full test suite locally** (pytest is not installed here either). Quick targeted checks (one file, one function) are fine.
- **Every strategy ships with tests** and is registered in `tyche/backtests/run_day.py` (`STRATEGIES`, plus `NATIVE_SIDE` if it picks its own side).
- **Confirm destructive or outward-facing actions with the full reach spelled out.** Look at the target first, then ask in one line: `Confirm action: <verb> <exact scope and count> <kind of object> on <platform> in <account/repo/branch>. <irreversible?> <who is affected> <what is not>`. Example: `Confirm action: delete all 23 published pages (artifacts) on claude.ai in account <account email>; cannot be undone; GitHub Actions artifacts are not affected.` Details and more examples in [07-safety-and-confirmation.md](doc/ai_helper/07-safety-and-confirmation.md).
- **Report faithfully.** Say what failed, what was not verified and which caveats apply (the Drive data looks synthetic; backtests have no fees, slippage or depth).

## Commands
- Backtest one strategy on a day: `python -m tyche.backtests.stream_day --local data/raw --date 2026-11-04 --strategies fair_value_v3 --limit 288   # or --folder-id for Drive`
- Live paper run (local test): `python -m tyche.live.paper --minutes 12 --out results/live/test.jsonl`
- Rebuild live stats and the README block: `python -m tyche.live.readme`
- Read a CI run: `python -m tyche.tools.ci_logs summary <run_id>` (also `trades`, `examples`)
- Quick local test without pytest: exec the test file and call its `test_*` functions (see [06-tool-use.md](doc/ai_helper/06-tool-use.md)).

## Gotchas
- `.gitignore` ignores `data/`, which also matches `tyche/data/`. New files there need `git add -f`.
- GitHub masks `{` and `}` in logs as `***` (a secret contains braces). Print CSV, not JSON.
- `workflow_dispatch` only works for workflows already on the default branch. Use a `pull_request` path trigger to test a new workflow from a branch.
- The README block between `LIVE_STATS_START` and `LIVE_STATS_END` is generated. Do not edit it by hand.
- Style: be concise, technical, answer exactly what was asked.
