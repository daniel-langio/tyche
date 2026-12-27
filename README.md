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

**17 runs, 529 markets observed** (2026-12-20 22:21 UTC to 2026-12-27 03:40 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (529 markets, 17 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 207 | 207 | 118/207 (57%) | +27.96 | +3.80 | +0.135 | 3.17 | 31 |
| `late_lockin` | 53 | 53 | 51/53 (96%) | +20.32 | +0.23 | +0.383 | 0.92 | 12 |
| `fair_value` | 290 | 290 | 139/290 (48%) | +20.31 | -4.90 | +0.070 | 3.54 | 63 |
| `late_lockin_no` | 38 | 38 | 34/38 (89%) | +16.73 | +1.67 | +0.440 | 0.85 | 14 |
| `fair_value_v2_no` | 205 | 205 | 103/205 (50%) | +16.58 | -1.53 | +0.081 | 3.57 | 37 |
| `fair_value_v3` | 137 | 137 | 91/137 (66%) | +16.13 | +2.00 | +0.118 | 4.26 | 11 |
| `fair_value_no` | 267 | 267 | 120/267 (45%) | +14.88 | -6.26 | +0.056 | 3.50 | 85 |
| `cheap_reversal_no` | 96 | 96 | 36/96 (38%) | +12.29 | +0.29 | +0.128 | 0.83 | 25 |
| `cheap_reversal` | 109 | 109 | 31/109 (28%) | +11.21 | -6.79 | +0.103 | 1.63 | 25 |
| `fair_value_v3_no` | 117 | 117 | 73/117 (62%) | +8.69 | -4.39 | +0.074 | 2.00 | 16 |
| `vol_breakout` | 480 | 1037 | 215/480 (45%) | +3.62 | -13.49 | +0.004 | 4.88 | 150 |
| `vol_breakout_inverse` | 517 | 1195 | 263/517 (51%) | -0.53 | -1.59 | -0.000 | 6.36 | 75 |
| `dip_bump` | 353 | 353 | 256/353 (73%) | -1.42 | -1.42 | -0.004 | 3.79 | 4 |
| `fair_value_v4_no` | 117 | 117 | 68/117 (58%) | -2.57 | -2.57 | -0.022 | 3.62 | 15 |
| `dip_bump_turn_no` | 157 | 157 | 90/157 (57%) | -3.04 | -3.04 | -0.019 | 3.74 | 0 |
| `dip_bump_no` | 363 | 363 | 256/363 (71%) | -3.33 | -3.33 | -0.009 | 5.71 | 4 |
| `fair_value_v4` | 137 | 137 | 78/137 (57%) | -3.71 | -3.71 | -0.027 | 4.94 | 10 |
| `dip_bump_turn` | 162 | 162 | 96/162 (59%) | -3.83 | -3.83 | -0.024 | 4.39 | 0 |
| `edge_mean_reversion` | 441 | 3878 | 195/441 (44%) | -4.68 | -24.68 | -0.001 | 9.56 | 51 |
| `edge_trend_following_inverse` | 391 | 2382 | 148/391 (38%) | -17.00 | -17.00 | -0.007 | 18.89 | 0 |
| `edge_momentum` | 390 | 2571 | 118/390 (30%) | -19.30 | -23.32 | -0.007 | 19.58 | 273 |
| `edge_trend_following` | 367 | 2239 | 96/367 (26%) | -24.25 | -25.28 | -0.011 | 24.25 | 41 |
| `trend_following_inverse` | 528 | 5175 | 182/528 (34%) | -27.21 | -41.21 | -0.005 | 28.30 | 0 |
| `edge_momentum_inverse` | 464 | 4561 | 193/464 (42%) | -27.88 | -23.91 | -0.006 | 28.11 | 141 |
| `edge_mean_reversion_inverse` | 423 | 2677 | 125/423 (30%) | -28.97 | -27.98 | -0.011 | 30.17 | 235 |
| `momentum` | 483 | 4727 | 167/483 (35%) | -32.57 | -35.61 | -0.007 | 33.02 | 399 |
| `mean_reversion` | 527 | 7538 | 226/527 (43%) | -34.35 | -48.39 | -0.005 | 34.54 | 232 |
| `mean_reversion_inverse` | 470 | 3908 | 120/470 (26%) | -40.36 | -43.38 | -0.010 | 40.55 | 402 |
| `momentum_inverse` | 529 | 8681 | 223/529 (42%) | -40.49 | -55.54 | -0.005 | 40.68 | 217 |
| `trend_following` | 518 | 5026 | 138/518 (27%) | -59.61 | -52.72 | -0.012 | 59.61 | 86 |

### Last run (33 markets, `run-20261226-2159.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `vol_breakout` | 31 | 58 | 15/31 (48%) | +3.14 | +0.14 | +0.054 | 1.18 | 8 |
| `fair_value_v2` | 19 | 19 | 11/19 (58%) | +2.75 | -0.26 | +0.145 | 1.11 | 2 |
| `fair_value_v3` | 12 | 12 | 9/12 (75%) | +2.17 | +0.16 | +0.181 | 0.86 | 1 |
| `cheap_reversal` | 10 | 10 | 3/10 (30%) | +1.54 | -0.46 | +0.154 | 0.38 | 3 |
| `fair_value_v2_no` | 13 | 13 | 7/13 (54%) | +1.50 | +1.49 | +0.115 | 1.16 | 3 |
| `late_lockin` | 4 | 4 | 4/4 (100%) | +1.27 | +0.27 | +0.318 | 0.00 | 2 |
| `edge_trend_following_inverse` | 28 | 168 | 15/28 (54%) | +1.02 | +1.02 | +0.006 | 0.57 | 0 |
| `fair_value` | 22 | 22 | 11/22 (50%) | +0.98 | -2.03 | +0.044 | 2.06 | 3 |
| `edge_mean_reversion_inverse` | 27 | 151 | 11/27 (41%) | +0.66 | +0.66 | +0.004 | 0.56 | 19 |
| `dip_bump` | 21 | 21 | 15/21 (71%) | +0.36 | +0.36 | +0.017 | 0.41 | 1 |
| `fair_value_no` | 16 | 16 | 7/16 (44%) | +0.21 | +0.20 | +0.013 | 1.70 | 5 |
| `fair_value_v3_no` | 8 | 8 | 5/8 (62%) | +0.21 | +0.20 | +0.026 | 1.25 | 1 |
| `dip_bump_no` | 21 | 21 | 16/21 (76%) | +0.03 | +0.03 | +0.001 | 0.91 | 2 |
| `dip_bump_turn` | 9 | 9 | 5/9 (56%) | +0.01 | +0.01 | +0.001 | 0.27 | 0 |
| `trend_following_inverse` | 32 | 298 | 15/32 (47%) | -0.44 | -0.44 | -0.002 | 1.22 | 0 |
| `fair_value_v4` | 12 | 12 | 7/12 (58%) | -0.47 | -0.47 | -0.040 | 0.85 | 1 |
| `fair_value_v4_no` | 8 | 8 | 5/8 (62%) | -0.56 | -0.56 | -0.070 | 1.27 | 1 |
| `dip_bump_turn_no` | 7 | 7 | 3/7 (43%) | -0.57 | -0.57 | -0.081 | 0.74 | 0 |
| `cheap_reversal_no` | 3 | 3 | 0/3 (0%) | -0.64 | -0.64 | -0.213 | 0.64 | 1 |
| `mean_reversion` | 32 | 396 | 12/32 (38%) | -0.73 | -3.73 | -0.002 | 1.81 | 16 |
| `edge_mean_reversion` | 29 | 251 | 11/29 (38%) | -0.97 | -3.97 | -0.004 | 1.56 | 4 |
| `vol_breakout_inverse` | 33 | 64 | 15/33 (45%) | -1.18 | -1.19 | -0.018 | 1.80 | 7 |
| `mean_reversion_inverse` | 30 | 194 | 9/30 (30%) | -1.34 | -1.34 | -0.007 | 1.34 | 30 |
| `edge_momentum` | 28 | 236 | 9/28 (32%) | -1.47 | -2.47 | -0.006 | 1.74 | 14 |
| `momentum` | 30 | 278 | 7/30 (23%) | -2.51 | -2.51 | -0.009 | 2.70 | 24 |
| `edge_momentum_inverse` | 32 | 284 | 12/32 (38%) | -2.83 | -2.83 | -0.010 | 2.83 | 11 |
| `edge_trend_following` | 28 | 167 | 6/28 (21%) | -3.57 | -3.58 | -0.021 | 3.57 | 3 |
| `momentum_inverse` | 33 | 451 | 12/33 (36%) | -4.46 | -4.46 | -0.010 | 4.46 | 16 |
| `trend_following` | 32 | 303 | 7/32 (22%) | -5.03 | -5.03 | -0.017 | 5.03 | 4 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
