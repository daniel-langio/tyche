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

**6 runs, 166 markets observed** (2026-12-20 22:21 UTC to 2026-12-22 20:00 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (166 markets, 6 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 67 | 67 | 42/67 (63%) | +13.18 | +2.11 | +0.197 | 1.11 | 3 |
| `late_lockin` | 24 | 24 | 22/24 (92%) | +9.47 | -0.59 | +0.394 | 0.92 | 2 |
| `fair_value_v3` | 42 | 42 | 30/42 (71%) | +7.27 | +2.21 | +0.173 | 1.10 | 1 |
| `fair_value` | 99 | 99 | 48/99 (48%) | +5.53 | -3.55 | +0.056 | 2.96 | 11 |
| `late_lockin_no` | 12 | 12 | 10/12 (83%) | +5.35 | +1.32 | +0.446 | 0.00 | 3 |
| `fair_value_v2_no` | 61 | 61 | 31/61 (51%) | +4.00 | -2.05 | +0.066 | 1.85 | 5 |
| `cheap_reversal_no` | 29 | 29 | 11/29 (38%) | +3.22 | +0.22 | +0.111 | 0.32 | 6 |
| `cheap_reversal` | 40 | 40 | 11/40 (28%) | +2.72 | -2.28 | +0.068 | 0.84 | 7 |
| `fair_value_no` | 85 | 85 | 37/85 (44%) | +1.66 | -6.41 | +0.019 | 3.50 | 20 |
| `dip_bump_no` | 115 | 115 | 85/115 (74%) | +0.64 | +0.64 | +0.006 | 2.51 | 2 |
| `fair_value_v3_no` | 34 | 34 | 19/34 (56%) | +0.59 | -4.44 | +0.017 | 1.39 | 4 |
| `vol_breakout_inverse` | 163 | 417 | 84/163 (52%) | +0.50 | +0.46 | +0.001 | 6.15 | 17 |
| `dip_bump_turn_no` | 63 | 63 | 37/63 (59%) | -0.43 | -0.43 | -0.007 | 1.27 | 0 |
| `dip_bump_turn` | 52 | 52 | 31/52 (60%) | -0.51 | -0.51 | -0.010 | 1.35 | 0 |
| `fair_value_v4_no` | 34 | 34 | 19/34 (56%) | -0.86 | -0.86 | -0.025 | 1.66 | 4 |
| `vol_breakout` | 153 | 380 | 67/153 (44%) | -0.97 | -7.04 | -0.003 | 4.09 | 34 |
| `dip_bump` | 117 | 117 | 83/117 (71%) | -1.16 | -1.16 | -0.010 | 2.25 | 1 |
| `edge_mean_reversion` | 142 | 1296 | 63/142 (44%) | -2.19 | -8.20 | -0.002 | 4.07 | 11 |
| `fair_value_v4` | 42 | 42 | 23/42 (55%) | -2.79 | -2.79 | -0.066 | 3.27 | 1 |
| `edge_trend_following_inverse` | 124 | 809 | 44/124 (35%) | -5.77 | -5.77 | -0.007 | 6.07 | 0 |
| `trend_following_inverse` | 166 | 1686 | 56/166 (34%) | -6.90 | -13.89 | -0.004 | 7.31 | 0 |
| `edge_momentum` | 128 | 1062 | 35/128 (27%) | -8.49 | -11.50 | -0.008 | 8.66 | 66 |
| `edge_trend_following` | 115 | 752 | 24/115 (21%) | -10.44 | -10.46 | -0.014 | 10.47 | 11 |
| `edge_mean_reversion_inverse` | 137 | 1001 | 42/137 (31%) | -11.04 | -10.05 | -0.011 | 11.46 | 54 |
| `edge_momentum_inverse` | 149 | 1586 | 52/149 (35%) | -11.53 | -9.55 | -0.007 | 11.91 | 33 |
| `mean_reversion` | 166 | 2499 | 76/166 (46%) | -13.20 | -17.22 | -0.005 | 15.70 | 51 |
| `momentum` | 156 | 2037 | 54/156 (35%) | -13.94 | -16.98 | -0.007 | 14.41 | 90 |
| `momentum_inverse` | 166 | 2982 | 62/166 (37%) | -17.02 | -20.07 | -0.006 | 18.30 | 49 |
| `mean_reversion_inverse` | 155 | 1730 | 46/155 (30%) | -17.04 | -18.06 | -0.010 | 17.24 | 89 |
| `trend_following` | 164 | 1593 | 37/164 (23%) | -23.61 | -18.68 | -0.015 | 23.69 | 28 |

### Last run (33 markets, `run-20261222-1417.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 9 | 9 | 8/9 (89%) | +4.26 | +2.25 | +0.473 | 0.38 | 1 |
| `late_lockin` | 4 | 4 | 4/4 (100%) | +2.06 | +0.05 | +0.515 | 0.00 | 1 |
| `vol_breakout_inverse` | 32 | 78 | 16/32 (50%) | +1.98 | +0.98 | +0.025 | 0.86 | 5 |
| `fair_value_v2_no` | 14 | 14 | 8/14 (57%) | +1.89 | +0.87 | +0.135 | 1.85 | 3 |
| `fair_value_v3` | 4 | 4 | 4/4 (100%) | +1.89 | +1.89 | +0.472 | 0.00 | 0 |
| `fair_value_no` | 17 | 17 | 8/17 (47%) | +1.79 | +0.77 | +0.105 | 1.35 | 8 |
| `fair_value` | 17 | 17 | 9/17 (53%) | +1.76 | -0.25 | +0.103 | 1.02 | 5 |
| `late_lockin_no` | 5 | 5 | 4/5 (80%) | +1.38 | +0.37 | +0.276 | 0.00 | 0 |
| `dip_bump_no` | 22 | 22 | 19/22 (86%) | +1.18 | +1.18 | +0.053 | 0.27 | 1 |
| `edge_mean_reversion` | 29 | 206 | 17/29 (59%) | +0.73 | -0.27 | +0.004 | 1.27 | 4 |
| `cheap_reversal` | 4 | 4 | 1/4 (25%) | +0.55 | -0.45 | +0.137 | 0.24 | 2 |
| `fair_value_v4_no` | 5 | 5 | 4/5 (80%) | +0.33 | +0.33 | +0.066 | 0.51 | 4 |
| `dip_bump_turn` | 11 | 11 | 7/11 (64%) | +0.31 | +0.31 | +0.029 | 0.12 | 0 |
| `cheap_reversal_no` | 5 | 5 | 2/5 (40%) | +0.20 | +0.20 | +0.040 | 0.32 | 1 |
| `fair_value_v4` | 4 | 4 | 3/4 (75%) | +0.14 | +0.14 | +0.035 | 0.34 | 0 |
| `fair_value_v3_no` | 5 | 5 | 3/5 (60%) | +0.01 | -0.99 | +0.002 | 1.13 | 4 |
| `momentum_inverse` | 33 | 512 | 16/33 (48%) | -0.01 | -1.01 | -0.000 | 1.50 | 18 |
| `dip_bump_turn_no` | 12 | 12 | 8/12 (67%) | -0.03 | -0.03 | -0.003 | 0.44 | 0 |
| `vol_breakout` | 27 | 57 | 14/27 (52%) | -0.07 | -1.08 | -0.001 | 1.10 | 17 |
| `dip_bump` | 24 | 24 | 16/24 (67%) | -0.15 | -0.15 | -0.006 | 0.47 | 0 |
| `edge_momentum` | 21 | 91 | 8/21 (38%) | -0.36 | -0.36 | -0.004 | 0.70 | 21 |
| `edge_mean_reversion_inverse` | 28 | 116 | 8/28 (29%) | -0.44 | -0.44 | -0.004 | 1.35 | 21 |
| `mean_reversion` | 33 | 421 | 19/33 (58%) | -0.50 | -1.50 | -0.001 | 3.00 | 17 |
| `momentum` | 27 | 155 | 9/27 (33%) | -0.57 | -0.57 | -0.004 | 1.10 | 32 |
| `edge_momentum_inverse` | 29 | 264 | 11/29 (38%) | -1.44 | -1.44 | -0.005 | 1.78 | 11 |
| `edge_trend_following_inverse` | 25 | 162 | 8/25 (32%) | -1.53 | -1.53 | -0.009 | 1.53 | 0 |
| `edge_trend_following` | 20 | 121 | 4/20 (20%) | -1.60 | -1.60 | -0.013 | 1.64 | 4 |
| `trend_following_inverse` | 33 | 339 | 11/33 (33%) | -2.19 | -3.19 | -0.006 | 3.15 | 0 |
| `mean_reversion_inverse` | 30 | 170 | 7/30 (23%) | -3.11 | -3.11 | -0.018 | 3.17 | 29 |
| `trend_following` | 33 | 285 | 6/33 (18%) | -3.93 | -2.94 | -0.014 | 4.01 | 9 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
