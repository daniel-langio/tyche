# Data, secrets and live paper trading

## Data and secrets
- The repo is public. Never commit secrets, keys, data files, Drive IDs or raw logs. Secrets: `GOOGLE_SERVICE_ACCOUNT_JSON`, `PMDATA_API_KEY`; variables: `TYCHE_DRIVE_FOLDER_ID`, `GDRIVE_FOLDER_ID`.
- Drive layout: `Tyche/data/raw/<YYYY-MM-DD>/btc-updown-5m-<epoch>/{bitcoin.csv, polymarket_orderbook.csv, polymarket_trades.csv, metadata.json}`. The service account has **viewer** access only, so CI cannot upload there.
- Available days: 2026-11-04 (~262 markets with raw files) and 2026-11-07 (56). 2026-11-14 was removed; do not reference it.
- Recorded quotes are event-driven (milliseconds); BTC is 1 per second. Live runs sample at about 1 Hz.
- Never fabricate or fill missing data. Skip incomplete markets and report the count.

## Live paper trading
- 30 arms (every strategy side) trade each live market. Fills mirror the backtest engine. Settlement uses Polymarket's resolved outcome; if it is not published within 15 minutes after the market, it uses the BTC proxy and flags the trade (`proxy_outcome`).
- Feeds: Polymarket gamma (`/markets?slug=`) and CLOB `/book?token_id=` (levels are not sorted: take max bid and min ask), BTC from `data-api.binance.vision` with a Coinbase fallback. Read-only GETs, no keys.
- Outputs: `live_run/runs/*.jsonl`, `live_run/stats.json`, and the generated README block. `python -m tyche.live.readme` rebuilds both.
- Changing the sampling rate or the arms changes what the README states; update `TARGET_HZ` in `stats.py` and the docs together.
