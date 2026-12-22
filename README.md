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

**5 runs, 133 markets observed** (2026-12-20 22:21 UTC to 2026-12-22 06:30 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (133 markets, 5 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 58 | 58 | 34/58 (59%) | +8.92 | -0.14 | +0.154 | 1.10 | 2 |
| `late_lockin` | 20 | 20 | 18/20 (90%) | +7.41 | -0.64 | +0.370 | 0.92 | 1 |
| `fair_value_v3` | 38 | 38 | 26/38 (68%) | +5.38 | +0.32 | +0.142 | 1.10 | 1 |
| `late_lockin_no` | 7 | 7 | 6/7 (86%) | +3.97 | +0.95 | +0.567 | 0.00 | 3 |
| `fair_value` | 82 | 82 | 39/82 (48%) | +3.77 | -3.30 | +0.046 | 2.96 | 6 |
| `cheap_reversal_no` | 24 | 24 | 9/24 (38%) | +3.02 | +0.02 | +0.126 | 0.31 | 5 |
| `cheap_reversal` | 36 | 36 | 10/36 (28%) | +2.17 | -1.83 | +0.060 | 0.84 | 5 |
| `fair_value_v2_no` | 47 | 47 | 23/47 (49%) | +2.11 | -2.93 | +0.045 | 1.66 | 2 |
| `fair_value_v3_no` | 29 | 29 | 16/29 (55%) | +0.58 | -3.45 | +0.020 | 1.39 | 0 |
| `fair_value_no` | 68 | 68 | 29/68 (43%) | -0.13 | -7.18 | -0.002 | 3.50 | 12 |
| `dip_bump_turn_no` | 51 | 51 | 29/51 (57%) | -0.40 | -0.40 | -0.008 | 0.91 | 0 |
| `dip_bump_no` | 93 | 93 | 66/93 (71%) | -0.54 | -0.54 | -0.006 | 2.51 | 1 |
| `dip_bump_turn` | 41 | 41 | 24/41 (59%) | -0.83 | -0.83 | -0.020 | 1.35 | 0 |
| `vol_breakout` | 126 | 323 | 53/126 (42%) | -0.89 | -5.95 | -0.003 | 4.09 | 17 |
| `dip_bump` | 93 | 93 | 67/93 (72%) | -1.01 | -1.01 | -0.011 | 2.25 | 1 |
| `fair_value_v4_no` | 29 | 29 | 15/29 (52%) | -1.19 | -1.19 | -0.041 | 1.66 | 0 |
| `vol_breakout_inverse` | 131 | 339 | 68/131 (52%) | -1.48 | -0.52 | -0.004 | 6.15 | 12 |
| `fair_value_v4` | 38 | 38 | 20/38 (53%) | -2.93 | -2.93 | -0.077 | 2.93 | 1 |
| `edge_mean_reversion` | 113 | 1090 | 46/113 (41%) | -2.93 | -7.93 | -0.003 | 3.82 | 7 |
| `edge_trend_following_inverse` | 99 | 647 | 36/99 (36%) | -4.24 | -4.24 | -0.007 | 4.60 | 0 |
| `trend_following_inverse` | 133 | 1347 | 45/133 (34%) | -4.71 | -10.70 | -0.004 | 5.33 | 0 |
| `edge_momentum` | 107 | 971 | 27/107 (25%) | -8.13 | -11.14 | -0.008 | 8.13 | 45 |
| `edge_trend_following` | 95 | 631 | 20/95 (21%) | -8.84 | -8.86 | -0.014 | 8.84 | 7 |
| `edge_momentum_inverse` | 120 | 1322 | 41/120 (34%) | -10.09 | -8.11 | -0.008 | 11.12 | 22 |
| `edge_mean_reversion_inverse` | 109 | 885 | 34/109 (31%) | -10.60 | -9.61 | -0.012 | 10.92 | 33 |
| `mean_reversion` | 133 | 2078 | 57/133 (43%) | -12.70 | -15.72 | -0.006 | 12.97 | 34 |
| `momentum` | 129 | 1882 | 45/129 (35%) | -13.37 | -16.41 | -0.007 | 13.64 | 58 |
| `mean_reversion_inverse` | 125 | 1560 | 39/125 (31%) | -13.93 | -14.95 | -0.009 | 14.36 | 60 |
| `momentum_inverse` | 133 | 2470 | 46/133 (35%) | -17.01 | -19.06 | -0.007 | 18.30 | 31 |
| `trend_following` | 131 | 1308 | 31/131 (24%) | -19.68 | -15.74 | -0.015 | 19.68 | 19 |

### Last run (33 markets, `run-20261222-0045.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `late_lockin_no` | 3 | 3 | 3/3 (100%) | +2.11 | +0.10 | +0.703 | 0.00 | 1 |
| `fair_value_v2` | 12 | 12 | 7/12 (58%) | +1.93 | -0.07 | +0.161 | 1.06 | 1 |
| `late_lockin` | 4 | 4 | 4/4 (100%) | +1.47 | -0.53 | +0.367 | 0.00 | 1 |
| `cheap_reversal_no` | 7 | 7 | 2/7 (29%) | +1.31 | -0.69 | +0.187 | 0.25 | 1 |
| `fair_value_v2_no` | 10 | 10 | 5/10 (50%) | +1.04 | -0.97 | +0.104 | 0.54 | 1 |
| `fair_value` | 16 | 16 | 7/16 (44%) | +0.74 | -1.27 | +0.046 | 1.36 | 3 |
| `vol_breakout_inverse` | 33 | 78 | 19/33 (58%) | +0.68 | -0.32 | +0.009 | 1.81 | 6 |
| `dip_bump_no` | 21 | 21 | 17/21 (81%) | +0.59 | +0.59 | +0.028 | 0.36 | 1 |
| `cheap_reversal` | 8 | 8 | 1/8 (12%) | +0.40 | -0.60 | +0.050 | 0.39 | 1 |
| `fair_value_v3` | 9 | 9 | 5/9 (56%) | +0.39 | -0.61 | +0.043 | 1.06 | 1 |
| `dip_bump` | 23 | 23 | 17/23 (74%) | +0.26 | +0.26 | +0.011 | 0.69 | 1 |
| `edge_mean_reversion` | 27 | 228 | 14/27 (52%) | +0.19 | -1.81 | +0.001 | 0.81 | 4 |
| `dip_bump_turn_no` | 13 | 13 | 8/13 (62%) | -0.08 | -0.08 | -0.006 | 0.33 | 0 |
| `edge_trend_following_inverse` | 24 | 156 | 12/24 (50%) | -0.13 | -0.13 | -0.001 | 0.68 | 0 |
| `dip_bump_turn` | 7 | 7 | 4/7 (57%) | -0.20 | -0.20 | -0.028 | 0.44 | 0 |
| `fair_value_v3_no` | 7 | 7 | 3/7 (43%) | -0.43 | -1.44 | -0.061 | 0.60 | 0 |
| `fair_value_no` | 16 | 16 | 5/16 (31%) | -0.51 | -2.52 | -0.032 | 1.55 | 4 |
| `fair_value_v4_no` | 7 | 7 | 3/7 (43%) | -0.62 | -0.62 | -0.089 | 0.84 | 0 |
| `fair_value_v4` | 9 | 9 | 5/9 (56%) | -0.90 | -0.90 | -0.100 | 1.16 | 1 |
| `edge_momentum_inverse` | 27 | 280 | 11/27 (41%) | -1.01 | -1.01 | -0.004 | 1.94 | 11 |
| `trend_following_inverse` | 33 | 345 | 13/33 (39%) | -1.13 | -2.13 | -0.003 | 1.44 | 0 |
| `mean_reversion` | 33 | 411 | 16/33 (48%) | -1.30 | -3.30 | -0.003 | 1.58 | 18 |
| `edge_momentum` | 23 | 144 | 4/23 (17%) | -1.51 | -1.51 | -0.011 | 1.51 | 21 |
| `momentum_inverse` | 33 | 526 | 14/33 (42%) | -1.52 | -3.52 | -0.003 | 3.11 | 16 |
| `vol_breakout` | 31 | 73 | 11/31 (35%) | -1.57 | -1.57 | -0.021 | 2.90 | 8 |
| `mean_reversion_inverse` | 29 | 189 | 9/29 (31%) | -1.74 | -1.74 | -0.009 | 2.06 | 29 |
| `edge_mean_reversion_inverse` | 25 | 127 | 8/25 (32%) | -2.17 | -2.17 | -0.017 | 2.21 | 16 |
| `momentum` | 32 | 240 | 9/32 (28%) | -2.60 | -2.60 | -0.011 | 2.60 | 29 |
| `edge_trend_following` | 24 | 153 | 4/24 (17%) | -2.85 | -2.85 | -0.019 | 2.85 | 3 |
| `trend_following` | 32 | 324 | 7/32 (22%) | -5.77 | -4.78 | -0.018 | 5.77 | 9 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
