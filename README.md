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

**7 runs, 199 markets observed** (2026-12-20 22:21 UTC to 2026-12-23 05:00 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (199 markets, 7 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 76 | 76 | 48/76 (63%) | +15.53 | +4.46 | +0.204 | 1.11 | 7 |
| `late_lockin` | 28 | 28 | 26/28 (93%) | +9.58 | -0.48 | +0.342 | 0.92 | 2 |
| `fair_value` | 112 | 112 | 57/112 (51%) | +9.36 | +0.27 | +0.084 | 2.96 | 18 |
| `fair_value_v3` | 48 | 48 | 34/48 (71%) | +8.15 | +3.08 | +0.170 | 1.10 | 2 |
| `late_lockin_no` | 16 | 16 | 14/16 (88%) | +7.91 | +0.89 | +0.495 | 0.00 | 4 |
| `fair_value_v2_no` | 67 | 67 | 37/67 (55%) | +7.77 | -2.28 | +0.116 | 1.85 | 6 |
| `cheap_reversal_no` | 36 | 36 | 16/36 (44%) | +5.12 | +1.12 | +0.142 | 0.32 | 7 |
| `fair_value_no` | 94 | 94 | 43/94 (46%) | +4.35 | -7.72 | +0.046 | 3.50 | 28 |
| `cheap_reversal` | 46 | 46 | 13/46 (28%) | +2.62 | -2.38 | +0.057 | 0.84 | 7 |
| `vol_breakout_inverse` | 196 | 494 | 101/196 (52%) | +2.18 | +0.14 | +0.004 | 6.15 | 20 |
| `dip_bump_no` | 136 | 136 | 102/136 (75%) | +1.15 | +1.15 | +0.009 | 2.51 | 2 |
| `fair_value_v3_no` | 35 | 35 | 20/35 (57%) | +0.85 | -5.18 | +0.024 | 1.39 | 4 |
| `dip_bump_turn_no` | 73 | 73 | 45/73 (62%) | +0.06 | +0.06 | +0.001 | 1.27 | 0 |
| `dip_bump_turn` | 62 | 62 | 39/62 (63%) | -0.10 | -0.10 | -0.002 | 1.35 | 0 |
| `fair_value_v4_no` | 35 | 35 | 19/35 (54%) | -0.90 | -0.90 | -0.026 | 1.66 | 4 |
| `edge_mean_reversion` | 169 | 1568 | 75/169 (44%) | -0.97 | -7.97 | -0.001 | 4.07 | 13 |
| `dip_bump` | 139 | 139 | 98/139 (71%) | -1.29 | -1.29 | -0.009 | 2.25 | 1 |
| `vol_breakout` | 184 | 447 | 79/184 (43%) | -1.46 | -6.53 | -0.003 | 4.27 | 41 |
| `fair_value_v4` | 48 | 48 | 28/48 (58%) | -2.07 | -2.07 | -0.043 | 3.27 | 2 |
| `edge_trend_following_inverse` | 148 | 1022 | 54/148 (36%) | -7.02 | -7.02 | -0.007 | 7.32 | 0 |
| `trend_following_inverse` | 199 | 2081 | 69/199 (35%) | -7.11 | -16.11 | -0.003 | 8.34 | 0 |
| `edge_momentum` | 151 | 1146 | 41/151 (27%) | -9.05 | -12.06 | -0.008 | 9.29 | 90 |
| `edge_trend_following` | 139 | 928 | 29/139 (21%) | -12.04 | -12.07 | -0.013 | 12.27 | 17 |
| `edge_mean_reversion_inverse` | 163 | 1133 | 53/163 (33%) | -12.21 | -11.22 | -0.011 | 12.61 | 74 |
| `edge_momentum_inverse` | 179 | 1924 | 66/179 (37%) | -13.18 | -11.21 | -0.007 | 13.41 | 45 |
| `mean_reversion` | 199 | 2997 | 90/199 (45%) | -15.45 | -19.48 | -0.005 | 15.70 | 66 |
| `momentum` | 188 | 2222 | 62/188 (33%) | -16.69 | -19.73 | -0.007 | 17.36 | 122 |
| `mean_reversion_inverse` | 182 | 1850 | 55/182 (30%) | -17.65 | -18.68 | -0.009 | 17.86 | 120 |
| `momentum_inverse` | 199 | 3547 | 79/199 (40%) | -17.69 | -24.74 | -0.005 | 18.87 | 64 |
| `trend_following` | 197 | 1971 | 44/197 (22%) | -28.49 | -23.55 | -0.015 | 28.73 | 38 |

### Last run (33 markets, `run-20261222-2315.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value` | 13 | 13 | 9/13 (69%) | +3.83 | +3.81 | +0.295 | 0.52 | 7 |
| `fair_value_v2_no` | 6 | 6 | 6/6 (100%) | +3.77 | -0.23 | +0.628 | 0.00 | 1 |
| `fair_value_no` | 9 | 9 | 6/9 (67%) | +2.69 | -1.31 | +0.299 | 0.47 | 8 |
| `late_lockin_no` | 4 | 4 | 4/4 (100%) | +2.57 | -0.43 | +0.642 | 0.00 | 1 |
| `fair_value_v2` | 9 | 9 | 6/9 (67%) | +2.35 | +2.34 | +0.261 | 0.52 | 4 |
| `cheap_reversal_no` | 7 | 7 | 5/7 (71%) | +1.90 | +0.90 | +0.271 | 0.06 | 1 |
| `vol_breakout_inverse` | 33 | 77 | 17/33 (52%) | +1.68 | -0.32 | +0.022 | 0.96 | 3 |
| `edge_mean_reversion` | 27 | 272 | 12/27 (44%) | +1.23 | +0.23 | +0.004 | 1.12 | 2 |
| `fair_value_v3` | 6 | 6 | 4/6 (67%) | +0.88 | +0.88 | +0.147 | 0.52 | 1 |
| `fair_value_v4` | 6 | 6 | 5/6 (83%) | +0.72 | +0.72 | +0.120 | 0.42 | 1 |
| `dip_bump_no` | 21 | 21 | 17/21 (81%) | +0.52 | +0.52 | +0.025 | 0.48 | 0 |
| `dip_bump_turn_no` | 10 | 10 | 8/10 (80%) | +0.48 | +0.48 | +0.049 | 0.21 | 0 |
| `dip_bump_turn` | 10 | 10 | 8/10 (80%) | +0.41 | +0.41 | +0.041 | 0.24 | 0 |
| `fair_value_v3_no` | 1 | 1 | 1/1 (100%) | +0.26 | -0.74 | +0.260 | 0.00 | 0 |
| `late_lockin` | 4 | 4 | 4/4 (100%) | +0.11 | +0.11 | +0.028 | 0.00 | 0 |
| `fair_value_v4_no` | 1 | 1 | 0/1 (0%) | -0.04 | -0.04 | -0.040 | 0.04 | 0 |
| `cheap_reversal` | 6 | 6 | 2/6 (33%) | -0.10 | -0.10 | -0.017 | 0.38 | 0 |
| `dip_bump` | 22 | 22 | 15/22 (68%) | -0.13 | -0.13 | -0.006 | 0.77 | 0 |
| `trend_following_inverse` | 33 | 395 | 13/33 (39%) | -0.21 | -2.21 | -0.001 | 1.36 | 0 |
| `vol_breakout` | 31 | 67 | 12/31 (39%) | -0.49 | +0.51 | -0.007 | 1.87 | 7 |
| `edge_momentum` | 23 | 84 | 6/23 (26%) | -0.56 | -0.56 | -0.007 | 0.80 | 24 |
| `mean_reversion_inverse` | 27 | 120 | 9/27 (33%) | -0.61 | -0.61 | -0.005 | 0.74 | 31 |
| `momentum_inverse` | 33 | 565 | 17/33 (52%) | -0.67 | -4.67 | -0.001 | 1.99 | 15 |
| `edge_mean_reversion_inverse` | 26 | 132 | 11/26 (42%) | -1.17 | -1.17 | -0.009 | 1.44 | 20 |
| `edge_trend_following_inverse` | 24 | 213 | 10/24 (42%) | -1.25 | -1.25 | -0.006 | 1.65 | 0 |
| `edge_trend_following` | 24 | 176 | 5/24 (21%) | -1.60 | -1.60 | -0.009 | 1.83 | 6 |
| `edge_momentum_inverse` | 30 | 338 | 14/30 (47%) | -1.66 | -1.66 | -0.005 | 1.81 | 12 |
| `mean_reversion` | 33 | 498 | 14/33 (42%) | -2.25 | -2.26 | -0.004 | 2.37 | 15 |
| `momentum` | 32 | 185 | 8/32 (25%) | -2.74 | -2.74 | -0.015 | 3.15 | 32 |
| `trend_following` | 33 | 378 | 7/33 (21%) | -4.87 | -4.88 | -0.013 | 5.11 | 10 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
