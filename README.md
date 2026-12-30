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

**25 runs, 793 markets observed** (2026-12-20 22:21 UTC to 2026-12-30 01:50 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (793 markets, 25 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 315 | 315 | 168/315 (53%) | +35.06 | +5.52 | +0.111 | 4.89 | 45 |
| `late_lockin_no` | 62 | 62 | 55/62 (89%) | +29.47 | +1.66 | +0.475 | 0.85 | 23 |
| `late_lockin` | 73 | 73 | 67/73 (92%) | +27.94 | -0.17 | +0.383 | 0.92 | 19 |
| `fair_value` | 432 | 432 | 199/432 (46%) | +27.76 | -7.84 | +0.064 | 6.77 | 98 |
| `fair_value_v2_no` | 329 | 329 | 167/329 (51%) | +26.35 | -6.56 | +0.080 | 3.66 | 51 |
| `fair_value_no` | 416 | 416 | 188/416 (45%) | +22.26 | -10.70 | +0.053 | 4.15 | 121 |
| `fair_value_v3` | 199 | 199 | 130/199 (65%) | +22.18 | +4.68 | +0.112 | 4.26 | 22 |
| `cheap_reversal_no` | 159 | 159 | 57/159 (36%) | +21.87 | -2.13 | +0.138 | 0.91 | 34 |
| `cheap_reversal` | 161 | 161 | 50/161 (31%) | +18.51 | -7.49 | +0.115 | 1.63 | 37 |
| `fair_value_v3_no` | 202 | 202 | 128/202 (63%) | +16.78 | -5.08 | +0.083 | 4.04 | 24 |
| `vol_breakout` | 701 | 1490 | 310/701 (44%) | +7.23 | -13.89 | +0.005 | 4.88 | 236 |
| `vol_breakout_inverse` | 769 | 1754 | 390/769 (51%) | -2.50 | -11.61 | -0.001 | 11.73 | 109 |
| `fair_value_v4` | 199 | 199 | 118/199 (59%) | -4.11 | -4.11 | -0.021 | 4.94 | 21 |
| `dip_bump_turn` | 246 | 246 | 148/246 (60%) | -4.62 | -4.62 | -0.019 | 5.25 | 1 |
| `dip_bump_turn_no` | 238 | 238 | 130/238 (55%) | -4.79 | -4.79 | -0.020 | 5.57 | 1 |
| `fair_value_v4_no` | 202 | 202 | 115/202 (57%) | -5.21 | -5.21 | -0.026 | 5.72 | 23 |
| `dip_bump` | 534 | 534 | 375/534 (70%) | -6.52 | -6.52 | -0.012 | 7.58 | 5 |
| `dip_bump_no` | 536 | 536 | 367/536 (68%) | -9.77 | -9.77 | -0.018 | 11.23 | 5 |
| `edge_mean_reversion` | 662 | 5753 | 287/662 (43%) | -13.01 | -42.01 | -0.002 | 19.40 | 65 |
| `edge_trend_following_inverse` | 574 | 3461 | 215/574 (37%) | -24.24 | -24.24 | -0.007 | 25.01 | 0 |
| `edge_momentum` | 583 | 3804 | 176/583 (30%) | -25.63 | -31.64 | -0.007 | 26.66 | 396 |
| `edge_trend_following` | 548 | 3304 | 148/548 (27%) | -35.41 | -36.45 | -0.011 | 35.41 | 55 |
| `edge_mean_reversion_inverse` | 623 | 3966 | 199/623 (32%) | -35.42 | -35.45 | -0.009 | 35.75 | 356 |
| `trend_following_inverse` | 788 | 7676 | 270/788 (34%) | -38.50 | -62.50 | -0.005 | 40.04 | 0 |
| `momentum` | 724 | 6956 | 251/724 (35%) | -48.11 | -53.16 | -0.007 | 49.63 | 601 |
| `mean_reversion_inverse` | 705 | 5929 | 200/705 (28%) | -48.75 | -57.51 | -0.008 | 49.07 | 610 |
| `edge_momentum_inverse` | 690 | 6629 | 286/690 (41%) | -49.28 | -47.30 | -0.007 | 49.84 | 217 |
| `momentum_inverse` | 793 | 12774 | 338/793 (43%) | -61.16 | -92.92 | -0.005 | 61.35 | 342 |
| `mean_reversion` | 788 | 11027 | 336/788 (43%) | -61.65 | -81.70 | -0.006 | 62.92 | 364 |
| `trend_following` | 778 | 7519 | 194/778 (25%) | -94.44 | -78.57 | -0.013 | 94.44 | 127 |

### Last run (33 markets, `run-20261229-2006.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `late_lockin_no` | 5 | 5 | 3/5 (60%) | +2.37 | -0.63 | +0.474 | 0.52 | 1 |
| `vol_breakout_inverse` | 31 | 73 | 16/31 (52%) | +2.09 | +0.08 | +0.029 | 0.79 | 2 |
| `fair_value_v3` | 7 | 7 | 6/7 (86%) | +2.03 | +1.02 | +0.290 | 0.53 | 3 |
| `fair_value_v2` | 13 | 13 | 7/13 (54%) | +1.77 | -0.23 | +0.136 | 0.94 | 3 |
| `cheap_reversal_no` | 11 | 11 | 4/11 (36%) | +1.37 | -0.63 | +0.124 | 0.73 | 0 |
| `trend_following_inverse` | 31 | 277 | 12/31 (39%) | +0.90 | -1.10 | +0.003 | 1.08 | 0 |
| `fair_value_v4` | 7 | 7 | 6/7 (86%) | +0.81 | +0.81 | +0.115 | 0.49 | 3 |
| `mean_reversion` | 33 | 426 | 17/33 (52%) | +0.80 | -0.20 | +0.002 | 2.34 | 15 |
| `edge_mean_reversion` | 25 | 200 | 12/25 (48%) | +0.78 | -0.22 | +0.004 | 1.63 | 1 |
| `momentum` | 29 | 280 | 17/29 (59%) | +0.42 | +0.42 | +0.002 | 0.83 | 26 |
| `late_lockin` | 1 | 1 | 1/1 (100%) | +0.36 | -0.64 | +0.360 | 0.00 | 2 |
| `dip_bump_turn_no` | 13 | 13 | 9/13 (69%) | +0.22 | +0.22 | +0.017 | 0.22 | 0 |
| `fair_value` | 17 | 17 | 7/17 (41%) | +0.19 | -1.81 | +0.011 | 1.14 | 3 |
| `vol_breakout` | 29 | 55 | 11/29 (38%) | +0.12 | +0.11 | +0.002 | 1.58 | 12 |
| `edge_trend_following_inverse` | 17 | 106 | 7/17 (41%) | -0.01 | -0.01 | -0.000 | 1.01 | 0 |
| `edge_momentum` | 22 | 143 | 10/22 (45%) | -0.04 | -0.04 | -0.000 | 0.82 | 11 |
| `dip_bump_turn` | 4 | 4 | 2/4 (50%) | -0.16 | -0.16 | -0.039 | 0.22 | 0 |
| `fair_value_no` | 15 | 15 | 6/15 (40%) | -0.21 | -2.23 | -0.014 | 1.09 | 5 |
| `fair_value_v3_no` | 8 | 8 | 4/8 (50%) | -0.34 | -1.35 | -0.043 | 0.93 | 0 |
| `cheap_reversal` | 4 | 4 | 0/4 (0%) | -0.48 | -0.48 | -0.120 | 0.48 | 1 |
| `dip_bump` | 17 | 17 | 9/17 (53%) | -0.54 | -0.54 | -0.032 | 1.31 | 0 |
| `dip_bump_no` | 25 | 25 | 15/25 (60%) | -0.61 | -0.61 | -0.024 | 1.05 | 0 |
| `edge_momentum_inverse` | 25 | 182 | 13/25 (52%) | -0.68 | -0.68 | -0.004 | 1.62 | 8 |
| `fair_value_v2_no` | 18 | 18 | 6/18 (33%) | -0.96 | -2.98 | -0.053 | 1.59 | 1 |
| `fair_value_v4_no` | 8 | 8 | 3/8 (38%) | -1.06 | -1.06 | -0.132 | 1.32 | 0 |
| `edge_trend_following` | 17 | 100 | 7/17 (41%) | -1.10 | -1.10 | -0.011 | 1.10 | 1 |
| `edge_mean_reversion_inverse` | 22 | 135 | 4/22 (18%) | -2.19 | -2.19 | -0.016 | 2.19 | 12 |
| `mean_reversion_inverse` | 29 | 281 | 6/29 (21%) | -2.29 | -4.29 | -0.008 | 2.42 | 23 |
| `momentum_inverse` | 33 | 447 | 11/33 (33%) | -2.99 | -3.99 | -0.007 | 3.53 | 14 |
| `trend_following` | 32 | 277 | 9/32 (28%) | -5.29 | -3.30 | -0.019 | 5.29 | 4 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
