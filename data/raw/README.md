# Historical raw data layout

Each UTC day has 288 five-minute markets. Store each market in
`data/raw/YYYY-MM-DD/HH-MM-SS/` with:
- `bitcoin.csv`: timestamp_ms,price_usd,source
- `polymarket.csv`: timestamp_ms,token_id,bid,ask,source
- `metadata.json`: market slug, token IDs, UTC start/end, source and completeness.

Use actual observations at 500 ms if available, otherwise 1 second or native
event resolution. Never fabricate missing prices or order-book quotes.
Three verified days (bear, flat, bull) would contain 864 market directories.
No historical raw datasets have been downloaded yet.
