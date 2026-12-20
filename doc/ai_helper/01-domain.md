# Domain facts and glossary

## Domain facts
- A market is `btc-updown-5m-<epoch>`; `<epoch>` is the window start (unix seconds), the window lasts 300 s. Token YES is **Up**, token NO is **Down**.
- A share pays **$1 only if its own side wins, otherwise $0**. Up wins when BTC at the end is at or above BTC at the start. (Real Polymarket resolves on a Chainlink feed, possibly a TWAP; we approximate with first vs last BTC price in our data.)
- NO prices are mirrored from the YES book: `NO ask = 1 - YES bid`, `NO bid = 1 - YES ask`.
- Polymarket minimum order is 5 shares and the tick is 0.01 (from the CLOB book response). Backtests assume 1 share, no fees, instant fill at the best quote.
- All PnL is per share in USD. "Win rate" is winning markets / markets the arm traded in (a market's PnL is the sum of its trades).

## Glossary
- **Arm**: one strategy on one side (`name` for YES or native, `name_inverse` for the NO inverse).
- **mtm**: marked to market; an open position is sold at the last bid. **Settled**: paid $1 or $0.
- **Edge**: model probability minus the price paid. **implied_up**: `Phi(gap / (sigma * sqrt(left)))`.
- **Hold to settlement**: enter once, never sell, collect the payout.
