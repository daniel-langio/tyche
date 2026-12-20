# Historical Bitcoin Up/Down 5-minute datasets

Place verified Polymarket historical YES-token quote CSV files in
`datasets/polymarket/bear/`, `flat/`, and `bull/`.
Each file must describe **one** five-minute market and include:
`timestamp_ms,btc_price,market_probability,bid,ask`.

Do not substitute Bitcoin spot candles for Polymarket order-book quotes.
For each selected October/November 2026 UTC day, retain provenance:
market slug and condition/token IDs, exchange/quote source, collection
timestamps, BTC price source, timezone, and extraction methodology.
Classify bear/flat/bull from the Bitcoin spot-price change using a
documented threshold chosen before backtesting; avoid cherry-picking.

PMData access requires a user-supplied API key and confirmation of the
historical export endpoint/schema. No actual historical market datasets
are included yet. The historical integration tests skip unavailable
regimes rather than presenting fabricated data as real.
