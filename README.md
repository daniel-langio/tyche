<p align="center">
  <img src="assets/ic_launcher_foreground.svg" alt="Tyche logo" width="160" />
</p>

# Tyche

> **Projet de recherche / Research project.** Tyche est une expérience de backtesting et de paper trading de stratégies sur marchés de prédiction, publiée à des fins d'étude. Ce n'est ni un conseil financier ni un service de trading, et son auteur n'est responsable d'aucun usage qui en est fait ; seule exception : la part de profit due par quiconque réalise un profit en argent réel avec ce code (voir [LICENSE](LICENSE)). *Tyche is an experiment in backtesting and paper-trading prediction-market strategies, published for study. It is not financial advice or a trading service, and its author takes no responsibility for what anyone does with it; the one exception is the profit share owed by anyone who makes real-money profit with it (see [LICENSE](LICENSE)).*

Prototype Python de recherche et de backtesting de stratégies sur Bitcoin et Polymarket. **Aucun ordre réel n'est envoyé.**

## Stratégies
Sept approches expérimentales : latence, retour à la moyenne, momentum, modèle probabiliste, déséquilibre du carnet, apprentissage automatique et **suivi de tendance précoce**.

La stratégie de suivi de tendance repère une hausse initiale du prix médian YES de Polymarket, évite les entrées après une hausse trop forte, puis sort lors d'un affaiblissement, d'une prise de profit ou d'un stop-loss. Elle est dans `tyche/strategies/trend_following.py` et expose `trend_following` (signal simple) et `TrendFollowing` (signal avec état). Les seuils sont expérimentaux et doivent être calibrés sur des données historiques hors échantillon. Le prix d'entrée est approximé par l'ask observé : les coûts et les exécutions réelles peuvent différer.

## Architecture
- `tyche/data/` : observations Bitcoin et Polymarket normalisées.
- `tyche/strategies/` : sept stratégies, une par fichier Python.
- `tyche/backtests/` : moteur de simulation sans look-ahead, avec frais configurables.
- `tests/` : tests automatisés ; `.github/workflows/ci.yml` : CI.

## Démarrage
```bash
python -m pip install -e ".[dev]"
pytest
```

Les flux API temps réel, l'archivage Parquet et les modèles entraînés restent à intégrer. Le prototype n'est pas un bot de trading en production. Les backtests ne garantissent aucun profit : liquidité, spread, frais, latence et résolution des marchés doivent être pris en compte.

## License

Draft [Tyche Profit-Share License](LICENSE). **Until the review is done and the final version is published, no use and no copy is permitted** (all rights reserved; GitHub's view-and-fork rights aside). The planned terms: free for research, backtesting and paper trading; 50% of net profit for real-money use. Source-available, not open source. Not legal advice.

## Live paper trading

`.github/workflows/live-paper.yml` runs every strategy (and its NO/inverse variants, 30 arms) on live
Polymarket BTC 5-minute Up/Down markets, 4 jobs per day of up to 335 minutes each. It only reads public
prices (Polymarket gamma and CLOB book, Binance/Coinbase BTC spot), places **no orders** and needs no secrets.
Fills follow the backtest engine (signal on the rows seen so far, fill at the next quote; one share; no fees,
top of book only). Each run commits its JSONL file to `live_run/runs/` on the default branch, recomputes `live_run/stats.json`
and rewrites the block below (`python -m tyche.live.readme` does the same by hand).

<!-- LIVE_STATS_START -->

**20 runs, 628 markets observed** (2026-12-20 22:21 UTC to 2026-12-28 04:10 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (628 markets, 20 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 246 | 246 | 133/246 (54%) | +26.51 | +4.01 | +0.108 | 4.89 | 39 |
| `late_lockin_no` | 52 | 52 | 47/52 (90%) | +23.70 | +1.89 | +0.456 | 0.85 | 14 |
| `late_lockin` | 58 | 58 | 55/58 (95%) | +22.85 | -0.25 | +0.394 | 0.92 | 14 |
| `fair_value_v2_no` | 252 | 252 | 130/252 (52%) | +20.82 | -3.31 | +0.083 | 3.66 | 46 |
| `fair_value` | 347 | 347 | 161/347 (46%) | +20.66 | -5.89 | +0.059 | 5.31 | 76 |
| `fair_value_no` | 324 | 324 | 147/324 (45%) | +18.33 | -8.83 | +0.057 | 4.15 | 104 |
| `fair_value_v3` | 161 | 161 | 106/161 (66%) | +18.31 | +5.84 | +0.114 | 4.26 | 15 |
| `cheap_reversal_no` | 114 | 114 | 44/114 (39%) | +16.92 | -0.08 | +0.148 | 0.91 | 32 |
| `cheap_reversal` | 125 | 125 | 37/125 (30%) | +13.37 | -6.63 | +0.107 | 1.63 | 30 |
| `fair_value_v3_no` | 154 | 154 | 94/154 (61%) | +8.97 | -7.13 | +0.058 | 4.04 | 23 |
| `vol_breakout` | 560 | 1188 | 246/560 (44%) | +5.10 | -12.02 | +0.004 | 4.88 | 184 |
| `vol_breakout_inverse` | 612 | 1394 | 311/612 (51%) | -2.38 | -8.45 | -0.002 | 9.69 | 86 |
| `dip_bump_turn_no` | 187 | 187 | 107/187 (57%) | -2.68 | -2.68 | -0.014 | 3.74 | 0 |
| `dip_bump` | 423 | 423 | 300/423 (71%) | -4.40 | -4.40 | -0.010 | 5.56 | 5 |
| `fair_value_v4` | 161 | 161 | 92/161 (57%) | -4.46 | -4.46 | -0.028 | 4.94 | 14 |
| `dip_bump_turn` | 199 | 199 | 118/199 (59%) | -4.51 | -4.51 | -0.023 | 5.22 | 0 |
| `fair_value_v4_no` | 154 | 154 | 86/154 (56%) | -4.89 | -4.89 | -0.032 | 5.43 | 22 |
| `dip_bump_no` | 421 | 421 | 296/421 (70%) | -5.62 | -5.62 | -0.013 | 7.33 | 4 |
| `edge_mean_reversion` | 524 | 4609 | 228/524 (44%) | -7.48 | -30.48 | -0.002 | 12.48 | 55 |
| `edge_trend_following_inverse` | 464 | 2757 | 175/464 (38%) | -18.88 | -18.88 | -0.007 | 19.18 | 0 |
| `edge_momentum` | 462 | 2994 | 137/462 (30%) | -22.89 | -27.90 | -0.008 | 23.13 | 327 |
| `edge_trend_following` | 441 | 2599 | 116/441 (26%) | -28.77 | -29.81 | -0.011 | 28.95 | 44 |
| `trend_following_inverse` | 627 | 6183 | 219/627 (35%) | -29.03 | -48.03 | -0.005 | 31.44 | 0 |
| `edge_mean_reversion_inverse` | 501 | 3218 | 154/501 (31%) | -34.62 | -33.64 | -0.011 | 35.07 | 276 |
| `edge_momentum_inverse` | 550 | 5356 | 229/550 (42%) | -36.14 | -33.17 | -0.007 | 36.37 | 168 |
| `momentum` | 574 | 5529 | 195/574 (34%) | -41.35 | -45.39 | -0.007 | 41.74 | 477 |
| `mean_reversion_inverse` | 561 | 4691 | 152/561 (27%) | -43.87 | -48.63 | -0.009 | 44.54 | 487 |
| `mean_reversion` | 624 | 8969 | 263/624 (42%) | -46.12 | -61.16 | -0.005 | 46.12 | 283 |
| `momentum_inverse` | 628 | 10315 | 266/628 (42%) | -47.51 | -71.56 | -0.005 | 49.48 | 263 |
| `trend_following` | 617 | 5996 | 155/617 (25%) | -74.64 | -63.75 | -0.012 | 74.64 | 104 |

### Last run (33 markets, `run-20261227-2225.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2_no` | 17 | 17 | 13/17 (76%) | +5.86 | +1.85 | +0.345 | 0.50 | 4 |
| `fair_value_no` | 17 | 17 | 11/17 (65%) | +4.40 | +0.39 | +0.259 | 0.64 | 6 |
| `cheap_reversal_no` | 7 | 7 | 5/7 (71%) | +3.67 | -0.33 | +0.525 | 0.26 | 1 |
| `late_lockin_no` | 5 | 5 | 5/5 (100%) | +3.63 | +0.63 | +0.726 | 0.00 | 0 |
| `fair_value_v3_no` | 12 | 12 | 8/12 (67%) | +1.84 | -0.17 | +0.153 | 0.50 | 4 |
| `momentum_inverse` | 33 | 544 | 18/33 (55%) | +1.73 | -3.27 | +0.003 | 2.41 | 19 |
| `trend_following_inverse` | 33 | 346 | 17/33 (52%) | +1.62 | -1.38 | +0.005 | 0.80 | 0 |
| `late_lockin` | 1 | 1 | 1/1 (100%) | +0.96 | -0.04 | +0.960 | 0.00 | 2 |
| `cheap_reversal` | 8 | 8 | 4/8 (50%) | +0.94 | +0.94 | +0.117 | 0.25 | 1 |
| `fair_value_v3` | 5 | 5 | 3/5 (60%) | +0.81 | +0.81 | +0.162 | 0.70 | 1 |
| `vol_breakout_inverse` | 31 | 64 | 18/31 (58%) | +0.68 | -1.32 | +0.011 | 1.74 | 3 |
| `mean_reversion_inverse` | 31 | 261 | 10/31 (32%) | +0.04 | -0.96 | +0.000 | 1.22 | 28 |
| `vol_breakout` | 27 | 54 | 9/27 (33%) | -0.06 | -0.07 | -0.001 | 1.88 | 7 |
| `fair_value_v4_no` | 12 | 12 | 7/12 (58%) | -0.08 | -0.08 | -0.007 | 0.86 | 4 |
| `edge_trend_following_inverse` | 21 | 116 | 13/21 (62%) | -0.14 | -0.14 | -0.001 | 0.72 | 0 |
| `dip_bump_turn_no` | 7 | 7 | 3/7 (43%) | -0.26 | -0.26 | -0.037 | 0.42 | 0 |
| `dip_bump_turn` | 17 | 17 | 11/17 (65%) | -0.45 | -0.45 | -0.026 | 0.86 | 0 |
| `fair_value_v2` | 8 | 8 | 2/8 (25%) | -0.72 | -0.72 | -0.090 | 1.76 | 2 |
| `dip_bump_no` | 14 | 14 | 8/14 (57%) | -0.79 | -0.79 | -0.056 | 1.15 | 0 |
| `fair_value_v4` | 5 | 5 | 2/5 (40%) | -0.81 | -0.81 | -0.162 | 1.20 | 1 |
| `fair_value` | 17 | 17 | 4/17 (24%) | -1.12 | -2.12 | -0.066 | 1.73 | 2 |
| `edge_mean_reversion_inverse` | 24 | 177 | 9/24 (38%) | -1.29 | -1.29 | -0.007 | 1.53 | 14 |
| `edge_trend_following` | 23 | 118 | 6/23 (26%) | -1.59 | -1.60 | -0.013 | 1.77 | 1 |
| `dip_bump` | 26 | 26 | 15/26 (58%) | -1.67 | -1.67 | -0.064 | 2.21 | 0 |
| `edge_mean_reversion` | 25 | 236 | 9/25 (36%) | -1.80 | -2.80 | -0.008 | 2.52 | 0 |
| `edge_momentum_inverse` | 26 | 249 | 15/26 (58%) | -1.96 | -1.96 | -0.008 | 2.55 | 14 |
| `edge_momentum` | 23 | 174 | 5/23 (22%) | -2.66 | -2.66 | -0.015 | 2.90 | 12 |
| `mean_reversion` | 33 | 445 | 8/33 (24%) | -6.14 | -5.14 | -0.014 | 6.60 | 12 |
| `momentum` | 32 | 341 | 9/32 (28%) | -6.68 | -6.68 | -0.020 | 6.81 | 23 |
| `trend_following` | 33 | 342 | 5/33 (15%) | -7.38 | -4.38 | -0.022 | 7.38 | 5 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
