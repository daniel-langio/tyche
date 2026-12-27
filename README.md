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

**18 runs, 562 markets observed** (2026-12-20 22:21 UTC to 2026-12-27 11:40 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (562 markets, 18 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 221 | 221 | 124/221 (56%) | +28.05 | +3.89 | +0.127 | 3.17 | 35 |
| `fair_value` | 308 | 308 | 149/308 (48%) | +23.36 | -3.85 | +0.076 | 3.54 | 70 |
| `late_lockin` | 55 | 55 | 53/55 (96%) | +22.32 | +0.23 | +0.406 | 0.92 | 12 |
| `fair_value_v3` | 144 | 144 | 97/144 (67%) | +18.04 | +3.90 | +0.125 | 4.26 | 13 |
| `late_lockin_no` | 39 | 39 | 35/39 (90%) | +16.80 | +1.74 | +0.431 | 0.85 | 14 |
| `fair_value_v2_no` | 218 | 218 | 107/218 (49%) | +14.06 | -4.05 | +0.065 | 3.57 | 40 |
| `cheap_reversal_no` | 100 | 100 | 38/100 (38%) | +13.30 | +0.30 | +0.133 | 0.91 | 25 |
| `fair_value_no` | 279 | 279 | 123/279 (44%) | +12.90 | -8.24 | +0.046 | 3.76 | 94 |
| `cheap_reversal` | 115 | 115 | 33/115 (29%) | +12.68 | -7.32 | +0.110 | 1.63 | 28 |
| `fair_value_v3_no` | 126 | 126 | 76/126 (60%) | +6.43 | -6.65 | +0.051 | 4.04 | 18 |
| `vol_breakout` | 506 | 1084 | 227/506 (45%) | +4.66 | -12.45 | +0.004 | 4.88 | 161 |
| `dip_bump` | 371 | 371 | 269/371 (73%) | -1.50 | -1.50 | -0.004 | 3.79 | 5 |
| `vol_breakout_inverse` | 549 | 1261 | 277/549 (50%) | -2.31 | -4.38 | -0.002 | 8.13 | 77 |
| `fair_value_v4` | 144 | 144 | 83/144 (58%) | -2.76 | -2.76 | -0.019 | 4.94 | 12 |
| `dip_bump_turn_no` | 170 | 170 | 97/170 (57%) | -2.79 | -2.79 | -0.016 | 3.74 | 0 |
| `edge_mean_reversion` | 470 | 4149 | 209/470 (44%) | -3.28 | -25.28 | -0.001 | 9.56 | 54 |
| `fair_value_v4_no` | 126 | 126 | 71/126 (56%) | -3.70 | -3.70 | -0.029 | 4.18 | 17 |
| `dip_bump_turn` | 171 | 171 | 101/171 (59%) | -4.23 | -4.23 | -0.025 | 4.52 | 0 |
| `dip_bump_no` | 382 | 382 | 266/382 (70%) | -5.73 | -5.73 | -0.015 | 6.98 | 4 |
| `edge_trend_following_inverse` | 416 | 2520 | 155/416 (37%) | -17.48 | -17.48 | -0.007 | 18.89 | 0 |
| `edge_momentum` | 416 | 2703 | 126/416 (30%) | -19.18 | -24.19 | -0.007 | 19.58 | 295 |
| `edge_trend_following` | 391 | 2373 | 101/391 (26%) | -26.48 | -27.52 | -0.011 | 26.48 | 42 |
| `trend_following_inverse` | 561 | 5499 | 194/561 (35%) | -28.99 | -42.99 | -0.005 | 29.30 | 0 |
| `edge_momentum_inverse` | 495 | 4865 | 204/495 (41%) | -30.49 | -27.52 | -0.006 | 30.75 | 150 |
| `edge_mean_reversion_inverse` | 450 | 2864 | 133/450 (30%) | -31.07 | -30.09 | -0.011 | 31.40 | 249 |
| `momentum` | 512 | 4928 | 177/512 (35%) | -33.36 | -37.40 | -0.007 | 33.62 | 427 |
| `mean_reversion` | 560 | 8049 | 243/560 (43%) | -34.29 | -50.33 | -0.004 | 34.77 | 251 |
| `mean_reversion_inverse` | 500 | 4190 | 129/500 (26%) | -43.58 | -46.60 | -0.010 | 43.77 | 429 |
| `momentum_inverse` | 562 | 9235 | 235/562 (42%) | -44.12 | -61.17 | -0.005 | 44.59 | 230 |
| `trend_following` | 551 | 5324 | 142/551 (26%) | -63.63 | -56.73 | -0.012 | 63.63 | 93 |

### Last run (33 markets, `run-20261227-0556.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value` | 18 | 18 | 10/18 (56%) | +3.05 | +1.04 | +0.170 | 1.44 | 7 |
| `late_lockin` | 2 | 2 | 2/2 (100%) | +2.00 | -0.00 | +0.999 | 0.00 | 0 |
| `fair_value_v3` | 7 | 7 | 6/7 (86%) | +1.91 | +1.90 | +0.273 | 0.57 | 2 |
| `cheap_reversal` | 6 | 6 | 2/6 (33%) | +1.48 | -0.53 | +0.246 | 0.15 | 3 |
| `edge_mean_reversion` | 29 | 271 | 14/29 (48%) | +1.40 | -0.60 | +0.005 | 0.79 | 3 |
| `vol_breakout` | 26 | 47 | 12/26 (46%) | +1.04 | +1.04 | +0.022 | 1.28 | 11 |
| `cheap_reversal_no` | 4 | 4 | 2/4 (50%) | +1.01 | +0.01 | +0.253 | 0.17 | 0 |
| `fair_value_v4` | 7 | 7 | 5/7 (71%) | +0.95 | +0.95 | +0.136 | 0.23 | 2 |
| `dip_bump_turn_no` | 13 | 13 | 7/13 (54%) | +0.25 | +0.25 | +0.019 | 0.49 | 0 |
| `edge_momentum` | 26 | 132 | 8/26 (31%) | +0.13 | -0.87 | +0.001 | 0.95 | 22 |
| `fair_value_v2` | 14 | 14 | 6/14 (43%) | +0.09 | +0.08 | +0.006 | 1.41 | 4 |
| `late_lockin_no` | 1 | 1 | 1/1 (100%) | +0.07 | +0.07 | +0.070 | 0.00 | 0 |
| `mean_reversion` | 33 | 511 | 17/33 (52%) | +0.06 | -1.94 | +0.000 | 2.13 | 19 |
| `dip_bump` | 18 | 18 | 13/18 (72%) | -0.08 | -0.08 | -0.004 | 0.48 | 1 |
| `dip_bump_turn` | 9 | 9 | 5/9 (56%) | -0.40 | -0.40 | -0.044 | 0.50 | 0 |
| `edge_trend_following_inverse` | 25 | 138 | 7/25 (28%) | -0.48 | -0.48 | -0.004 | 0.73 | 0 |
| `momentum` | 29 | 201 | 10/29 (34%) | -0.79 | -1.79 | -0.004 | 1.59 | 28 |
| `fair_value_v4_no` | 9 | 9 | 3/9 (33%) | -1.13 | -1.13 | -0.126 | 1.36 | 2 |
| `trend_following_inverse` | 33 | 324 | 12/33 (36%) | -1.78 | -1.78 | -0.005 | 2.16 | 0 |
| `vol_breakout_inverse` | 32 | 66 | 14/32 (44%) | -1.78 | -2.78 | -0.027 | 2.39 | 2 |
| `fair_value_no` | 12 | 12 | 3/12 (25%) | -1.98 | -1.98 | -0.165 | 2.73 | 9 |
| `edge_mean_reversion_inverse` | 27 | 187 | 8/27 (30%) | -2.11 | -2.11 | -0.011 | 2.15 | 14 |
| `edge_trend_following` | 24 | 134 | 5/24 (21%) | -2.23 | -2.23 | -0.017 | 2.23 | 1 |
| `fair_value_v3_no` | 9 | 9 | 3/9 (33%) | -2.26 | -2.26 | -0.251 | 3.08 | 2 |
| `dip_bump_no` | 19 | 19 | 10/19 (53%) | -2.40 | -2.40 | -0.126 | 2.61 | 0 |
| `fair_value_v2_no` | 13 | 13 | 4/13 (31%) | -2.52 | -2.52 | -0.194 | 3.05 | 3 |
| `edge_momentum_inverse` | 31 | 304 | 11/31 (35%) | -2.61 | -3.61 | -0.009 | 2.64 | 9 |
| `mean_reversion_inverse` | 30 | 282 | 9/30 (30%) | -3.22 | -3.22 | -0.011 | 3.22 | 27 |
| `momentum_inverse` | 33 | 554 | 12/33 (36%) | -3.63 | -5.63 | -0.007 | 4.44 | 13 |
| `trend_following` | 33 | 298 | 4/33 (12%) | -4.02 | -4.02 | -0.013 | 4.02 | 7 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
