# Analysis and tuning rules

## Analysis and tuning rules
- Pick rules on one day, score on another. Never tune on a day you report as a holdout. If a day was looked at while choosing rules, say so.
- Explain losses with post-entry diagnostics, but write the rule using entry-time features only.
- Judge a filter by PnL per trade, total PnL, win rate, max drawdown and worst losing streak together. A higher win rate alone is not an improvement.
- Always state caveats: single-day samples, synthetic-looking data (quotes in Drive sometimes disagree with the BTC series, and the BTC feed can freeze), approximated settlement, no costs.
- Do not present a 100% win rate on settled results as an edge when the signal and the settlement use the same BTC data.
