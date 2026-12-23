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

**9 runs, 265 markets observed** (2026-12-20 22:21 UTC to 2026-12-23 19:40 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (265 markets, 9 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 102 | 102 | 61/102 (60%) | +18.66 | +4.57 | +0.183 | 2.14 | 11 |
| `fair_value_v3` | 61 | 61 | 45/61 (74%) | +12.28 | +4.20 | +0.201 | 1.11 | 2 |
| `fair_value` | 141 | 141 | 71/141 (50%) | +12.05 | -1.06 | +0.086 | 2.96 | 26 |
| `late_lockin` | 31 | 31 | 29/31 (94%) | +11.56 | -0.50 | +0.373 | 0.92 | 4 |
| `late_lockin_no` | 19 | 19 | 16/19 (84%) | +8.96 | +0.94 | +0.472 | 0.00 | 7 |
| `cheap_reversal_no` | 49 | 49 | 24/49 (49%) | +8.35 | +1.35 | +0.170 | 0.32 | 10 |
| `fair_value_v2_no` | 89 | 89 | 45/89 (51%) | +7.41 | -3.65 | +0.083 | 3.57 | 15 |
| `cheap_reversal` | 60 | 60 | 18/60 (30%) | +4.83 | -4.17 | +0.081 | 1.62 | 8 |
| `fair_value_no` | 123 | 123 | 53/123 (43%) | +4.54 | -9.54 | +0.037 | 3.50 | 43 |
| `vol_breakout` | 243 | 564 | 105/243 (43%) | +1.26 | -6.82 | +0.002 | 4.88 | 69 |
| `vol_breakout_inverse` | 261 | 648 | 134/261 (51%) | +1.11 | -1.94 | +0.002 | 6.15 | 28 |
| `fair_value_v3_no` | 49 | 49 | 27/49 (55%) | +0.88 | -7.16 | +0.018 | 2.00 | 9 |
| `dip_bump_no` | 177 | 177 | 131/177 (74%) | +0.71 | +0.71 | +0.004 | 2.51 | 2 |
| `dip_bump_turn_no` | 90 | 90 | 57/90 (63%) | +0.53 | +0.53 | +0.006 | 1.27 | 0 |
| `edge_mean_reversion` | 218 | 2050 | 97/218 (44%) | +0.39 | -9.61 | +0.000 | 4.07 | 13 |
| `dip_bump_turn` | 87 | 87 | 53/87 (61%) | -0.68 | -0.68 | -0.008 | 1.35 | 0 |
| `fair_value_v4` | 61 | 61 | 37/61 (61%) | -1.17 | -1.17 | -0.019 | 3.27 | 2 |
| `dip_bump` | 184 | 184 | 130/184 (71%) | -2.36 | -2.36 | -0.013 | 3.43 | 1 |
| `fair_value_v4_no` | 49 | 49 | 26/49 (53%) | -2.44 | -2.44 | -0.050 | 3.62 | 9 |
| `edge_trend_following_inverse` | 193 | 1302 | 70/193 (36%) | -8.77 | -8.77 | -0.007 | 9.10 | 0 |
| `edge_momentum` | 193 | 1385 | 54/193 (28%) | -10.27 | -13.28 | -0.007 | 10.58 | 126 |
| `trend_following_inverse` | 265 | 2742 | 97/265 (37%) | -10.92 | -20.92 | -0.004 | 12.22 | 0 |
| `edge_trend_following` | 180 | 1178 | 40/180 (22%) | -14.76 | -14.78 | -0.013 | 14.77 | 20 |
| `edge_mean_reversion_inverse` | 208 | 1347 | 65/208 (31%) | -15.40 | -14.42 | -0.011 | 15.73 | 107 |
| `edge_momentum_inverse` | 231 | 2467 | 91/231 (39%) | -15.99 | -14.01 | -0.006 | 16.26 | 62 |
| `mean_reversion` | 265 | 3953 | 118/265 (45%) | -17.43 | -23.46 | -0.004 | 19.22 | 97 |
| `momentum` | 248 | 2646 | 87/248 (35%) | -17.94 | -20.98 | -0.007 | 19.09 | 181 |
| `momentum_inverse` | 265 | 4631 | 107/265 (40%) | -21.50 | -31.55 | -0.005 | 23.80 | 94 |
| `mean_reversion_inverse` | 237 | 2119 | 62/237 (26%) | -21.96 | -22.98 | -0.010 | 22.15 | 183 |
| `trend_following` | 261 | 2604 | 62/261 (24%) | -36.18 | -30.26 | -0.014 | 36.30 | 46 |

### Last run (33 markets, `run-20261223-1359.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v3` | 7 | 7 | 7/7 (100%) | +3.58 | +1.57 | +0.511 | 0.00 | 0 |
| `vol_breakout` | 29 | 58 | 15/29 (52%) | +3.45 | +1.45 | +0.059 | 0.77 | 15 |
| `cheap_reversal` | 5 | 5 | 4/5 (80%) | +2.67 | -0.33 | +0.533 | 0.08 | 0 |
| `fair_value_v2` | 10 | 10 | 6/10 (60%) | +2.48 | +0.47 | +0.248 | 0.35 | 2 |
| `fair_value` | 13 | 13 | 7/13 (54%) | +2.37 | -0.64 | +0.182 | 1.12 | 3 |
| `cheap_reversal_no` | 8 | 8 | 5/8 (62%) | +2.03 | +0.03 | +0.254 | 0.24 | 2 |
| `fair_value_no` | 15 | 15 | 7/15 (47%) | +2.03 | +0.03 | +0.135 | 1.27 | 8 |
| `edge_mean_reversion` | 21 | 235 | 11/21 (52%) | +1.83 | -0.17 | +0.008 | 1.31 | 0 |
| `fair_value_v4` | 7 | 7 | 5/7 (71%) | +0.95 | +0.95 | +0.136 | 0.07 | 0 |
| `late_lockin` | 1 | 1 | 1/1 (100%) | +0.94 | -0.07 | +0.935 | 0.00 | 2 |
| `fair_value_v4_no` | 7 | 7 | 5/7 (71%) | +0.41 | +0.41 | +0.059 | 0.52 | 2 |
| `dip_bump_no` | 21 | 21 | 17/21 (81%) | +0.22 | +0.22 | +0.011 | 0.68 | 0 |
| `dip_bump_turn_no` | 12 | 12 | 8/12 (67%) | +0.16 | +0.16 | +0.013 | 0.25 | 0 |
| `late_lockin_no` | 2 | 2 | 1/2 (50%) | +0.05 | +0.05 | +0.025 | 0.00 | 2 |
| `fair_value_v2_no` | 14 | 14 | 5/14 (36%) | -0.00 | -1.00 | -0.000 | 1.84 | 3 |
| `fair_value_v3_no` | 7 | 7 | 3/7 (43%) | -0.14 | -1.14 | -0.020 | 0.97 | 2 |
| `momentum` | 28 | 219 | 12/28 (43%) | -0.22 | -0.22 | -0.001 | 1.16 | 30 |
| `vol_breakout_inverse` | 33 | 75 | 16/33 (48%) | -0.27 | -1.27 | -0.004 | 2.42 | 4 |
| `dip_bump_turn` | 10 | 10 | 6/10 (60%) | -0.28 | -0.28 | -0.028 | 0.61 | 0 |
| `edge_momentum` | 21 | 125 | 6/21 (29%) | -0.36 | -0.36 | -0.003 | 0.67 | 14 |
| `edge_trend_following_inverse` | 19 | 134 | 10/19 (53%) | -0.40 | -0.40 | -0.003 | 0.46 | 0 |
| `mean_reversion` | 33 | 496 | 15/33 (45%) | -1.12 | -3.12 | -0.002 | 3.17 | 15 |
| `dip_bump` | 23 | 23 | 16/23 (70%) | -1.12 | -1.12 | -0.049 | 1.45 | 0 |
| `edge_momentum_inverse` | 24 | 273 | 14/24 (58%) | -1.23 | -1.23 | -0.004 | 1.86 | 8 |
| `momentum_inverse` | 33 | 581 | 13/33 (39%) | -1.39 | -3.39 | -0.002 | 3.76 | 15 |
| `edge_trend_following` | 19 | 124 | 4/19 (21%) | -1.66 | -1.66 | -0.013 | 1.70 | 1 |
| `trend_following_inverse` | 33 | 340 | 15/33 (45%) | -1.77 | -2.77 | -0.005 | 2.76 | 0 |
| `edge_mean_reversion_inverse` | 20 | 107 | 5/20 (25%) | -2.18 | -2.18 | -0.020 | 2.37 | 14 |
| `mean_reversion_inverse` | 28 | 163 | 3/28 (11%) | -2.94 | -2.94 | -0.018 | 3.00 | 30 |
| `trend_following` | 32 | 331 | 9/32 (28%) | -3.88 | -2.88 | -0.012 | 4.02 | 4 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
