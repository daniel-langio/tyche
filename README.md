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

**16 runs, 496 markets observed** (2026-12-20 22:21 UTC to 2026-12-26 19:05 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (496 markets, 16 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 188 | 188 | 107/188 (57%) | +25.21 | +4.06 | +0.134 | 3.17 | 29 |
| `fair_value` | 268 | 268 | 128/268 (48%) | +19.33 | -2.87 | +0.072 | 3.54 | 60 |
| `late_lockin` | 49 | 49 | 47/49 (96%) | +19.05 | -0.03 | +0.389 | 0.92 | 10 |
| `late_lockin_no` | 38 | 38 | 34/38 (89%) | +16.73 | +1.67 | +0.440 | 0.85 | 14 |
| `fair_value_v2_no` | 192 | 192 | 96/192 (50%) | +15.08 | -3.02 | +0.079 | 3.57 | 34 |
| `fair_value_no` | 251 | 251 | 113/251 (45%) | +14.67 | -6.46 | +0.059 | 3.50 | 80 |
| `fair_value_v3` | 125 | 125 | 82/125 (66%) | +13.96 | +1.84 | +0.112 | 4.26 | 10 |
| `cheap_reversal_no` | 93 | 93 | 36/93 (39%) | +12.93 | +0.93 | +0.139 | 0.83 | 24 |
| `cheap_reversal` | 99 | 99 | 28/99 (28%) | +9.67 | -6.33 | +0.098 | 1.63 | 22 |
| `fair_value_v3_no` | 109 | 109 | 68/109 (62%) | +8.48 | -4.59 | +0.078 | 2.00 | 15 |
| `vol_breakout_inverse` | 484 | 1131 | 248/484 (51%) | +0.66 | -0.41 | +0.001 | 6.15 | 68 |
| `vol_breakout` | 449 | 979 | 200/449 (45%) | +0.48 | -13.63 | +0.001 | 4.88 | 142 |
| `dip_bump` | 332 | 332 | 241/332 (73%) | -1.78 | -1.78 | -0.005 | 3.79 | 3 |
| `fair_value_v4_no` | 109 | 109 | 63/109 (58%) | -2.01 | -2.01 | -0.018 | 3.62 | 14 |
| `dip_bump_turn_no` | 150 | 150 | 87/150 (58%) | -2.47 | -2.47 | -0.017 | 3.51 | 0 |
| `fair_value_v4` | 125 | 125 | 71/125 (57%) | -3.24 | -3.24 | -0.026 | 4.94 | 9 |
| `dip_bump_no` | 342 | 342 | 240/342 (70%) | -3.36 | -3.36 | -0.010 | 5.71 | 2 |
| `edge_mean_reversion` | 412 | 3627 | 184/412 (45%) | -3.70 | -20.70 | -0.001 | 9.01 | 47 |
| `dip_bump_turn` | 153 | 153 | 91/153 (59%) | -3.84 | -3.84 | -0.025 | 4.18 | 0 |
| `edge_momentum` | 362 | 2335 | 109/362 (30%) | -17.84 | -20.85 | -0.008 | 17.84 | 259 |
| `edge_trend_following_inverse` | 363 | 2214 | 133/363 (37%) | -18.02 | -18.02 | -0.008 | 18.34 | 0 |
| `edge_trend_following` | 339 | 2072 | 90/339 (27%) | -20.67 | -21.71 | -0.010 | 20.67 | 38 |
| `edge_momentum_inverse` | 432 | 4277 | 181/432 (42%) | -25.05 | -21.08 | -0.006 | 25.44 | 130 |
| `trend_following_inverse` | 496 | 4877 | 167/496 (34%) | -26.77 | -40.77 | -0.005 | 27.20 | 0 |
| `edge_mean_reversion_inverse` | 396 | 2526 | 114/396 (29%) | -29.63 | -28.64 | -0.012 | 29.96 | 216 |
| `momentum` | 453 | 4449 | 160/453 (35%) | -30.05 | -33.10 | -0.007 | 31.58 | 375 |
| `mean_reversion` | 495 | 7142 | 214/495 (43%) | -33.62 | -44.66 | -0.005 | 33.77 | 216 |
| `momentum_inverse` | 496 | 8230 | 211/496 (43%) | -36.03 | -51.08 | -0.004 | 36.27 | 201 |
| `mean_reversion_inverse` | 440 | 3714 | 111/440 (25%) | -39.02 | -42.04 | -0.011 | 39.85 | 372 |
| `trend_following` | 486 | 4723 | 131/486 (27%) | -54.59 | -47.68 | -0.012 | 54.59 | 82 |

### Last run (33 markets, `run-20261226-1322.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `late_lockin_no` | 5 | 5 | 5/5 (100%) | +3.80 | +0.78 | +0.761 | 0.00 | 0 |
| `fair_value` | 23 | 23 | 12/23 (52%) | +1.88 | +1.85 | +0.082 | 1.72 | 6 |
| `fair_value_no` | 18 | 18 | 9/18 (50%) | +1.73 | -2.28 | +0.096 | 0.99 | 8 |
| `cheap_reversal` | 5 | 5 | 2/5 (40%) | +1.50 | -0.50 | +0.300 | 0.19 | 1 |
| `fair_value_v2` | 21 | 21 | 11/21 (52%) | +1.48 | +1.45 | +0.070 | 1.57 | 2 |
| `cheap_reversal_no` | 9 | 9 | 3/9 (33%) | +1.28 | +0.28 | +0.142 | 0.19 | 2 |
| `fair_value_v3_no` | 8 | 8 | 6/8 (75%) | +1.21 | -0.79 | +0.151 | 0.66 | 3 |
| `late_lockin` | 4 | 4 | 4/4 (100%) | +1.10 | +0.09 | +0.275 | 0.00 | 0 |
| `dip_bump` | 22 | 22 | 20/22 (91%) | +1.05 | +1.05 | +0.048 | 0.21 | 1 |
| `dip_bump_no` | 27 | 27 | 22/27 (81%) | +0.68 | +0.68 | +0.025 | 0.58 | 0 |
| `dip_bump_turn_no` | 6 | 6 | 4/6 (67%) | +0.42 | +0.42 | +0.070 | 0.09 | 0 |
| `vol_breakout_inverse` | 31 | 66 | 15/31 (48%) | +0.19 | +0.19 | +0.003 | 1.64 | 4 |
| `fair_value_v2_no` | 12 | 12 | 5/12 (42%) | -0.05 | -2.05 | -0.004 | 1.44 | 7 |
| `dip_bump_turn` | 8 | 8 | 5/8 (62%) | -0.20 | -0.20 | -0.025 | 0.46 | 0 |
| `fair_value_v4` | 13 | 13 | 6/13 (46%) | -0.30 | -0.30 | -0.024 | 1.36 | 0 |
| `fair_value_v4_no` | 8 | 8 | 3/8 (38%) | -0.39 | -0.39 | -0.049 | 0.83 | 2 |
| `edge_momentum_inverse` | 30 | 291 | 13/30 (43%) | -0.87 | -0.87 | -0.003 | 2.05 | 9 |
| `vol_breakout` | 28 | 53 | 11/28 (39%) | -1.17 | -1.19 | -0.022 | 2.79 | 12 |
| `fair_value_v3` | 13 | 13 | 6/13 (46%) | -1.19 | -0.21 | -0.091 | 2.54 | 0 |
| `edge_trend_following` | 28 | 160 | 8/28 (29%) | -1.32 | -1.32 | -0.008 | 1.32 | 1 |
| `edge_trend_following_inverse` | 28 | 136 | 9/28 (32%) | -1.49 | -1.49 | -0.011 | 1.89 | 0 |
| `momentum_inverse` | 33 | 519 | 15/33 (45%) | -1.57 | -3.57 | -0.003 | 3.30 | 14 |
| `momentum` | 29 | 312 | 7/29 (24%) | -1.58 | -1.58 | -0.005 | 2.84 | 25 |
| `trend_following_inverse` | 33 | 321 | 11/33 (33%) | -1.93 | -2.93 | -0.006 | 2.05 | 0 |
| `edge_mean_reversion` | 31 | 311 | 12/31 (39%) | -2.08 | -3.08 | -0.007 | 2.50 | 7 |
| `mean_reversion_inverse` | 31 | 328 | 9/31 (29%) | -2.18 | -3.18 | -0.007 | 2.82 | 26 |
| `edge_momentum` | 29 | 216 | 6/29 (21%) | -2.71 | -2.71 | -0.013 | 2.71 | 16 |
| `trend_following` | 33 | 340 | 8/33 (24%) | -2.80 | -2.81 | -0.008 | 2.80 | 4 |
| `edge_mean_reversion_inverse` | 31 | 256 | 6/31 (19%) | -3.09 | -3.09 | -0.012 | 3.09 | 16 |
| `mean_reversion` | 33 | 531 | 13/33 (39%) | -4.21 | -4.21 | -0.008 | 4.36 | 19 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
