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

**4 runs, 100 markets observed** (2026-12-20 22:21 UTC to 2026-12-21 21:25 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (100 markets, 4 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 46 | 46 | 27/46 (59%) | +6.99 | -0.07 | +0.152 | 1.10 | 1 |
| `late_lockin` | 16 | 16 | 14/16 (88%) | +5.94 | -0.11 | +0.371 | 0.92 | 0 |
| `fair_value_v3` | 29 | 29 | 21/29 (72%) | +4.99 | +0.94 | +0.172 | 1.10 | 0 |
| `fair_value` | 66 | 66 | 32/66 (48%) | +3.03 | -2.03 | +0.046 | 2.96 | 3 |
| `late_lockin_no` | 4 | 4 | 3/4 (75%) | +1.86 | +0.86 | +0.465 | 0.00 | 2 |
| `cheap_reversal` | 28 | 28 | 9/28 (32%) | +1.77 | -1.23 | +0.063 | 0.71 | 4 |
| `cheap_reversal_no` | 17 | 17 | 7/17 (41%) | +1.71 | +0.70 | +0.100 | 0.31 | 4 |
| `fair_value_v2_no` | 37 | 37 | 18/37 (49%) | +1.07 | -1.95 | +0.029 | 1.66 | 1 |
| `fair_value_v3_no` | 22 | 22 | 13/22 (59%) | +1.01 | -2.01 | +0.046 | 1.39 | 0 |
| `vol_breakout` | 95 | 250 | 42/95 (44%) | +0.67 | -4.39 | +0.003 | 4.09 | 9 |
| `fair_value_no` | 52 | 52 | 24/52 (46%) | +0.38 | -4.66 | +0.007 | 3.50 | 8 |
| `dip_bump_turn_no` | 38 | 38 | 21/38 (55%) | -0.31 | -0.31 | -0.008 | 0.74 | 0 |
| `fair_value_v4_no` | 22 | 22 | 12/22 (55%) | -0.57 | -0.57 | -0.026 | 0.99 | 0 |
| `dip_bump_turn` | 34 | 34 | 20/34 (59%) | -0.63 | -0.63 | -0.018 | 0.92 | 0 |
| `dip_bump_no` | 72 | 72 | 49/72 (68%) | -1.13 | -1.13 | -0.016 | 2.51 | 0 |
| `dip_bump` | 70 | 70 | 50/70 (71%) | -1.27 | -1.27 | -0.018 | 2.06 | 0 |
| `fair_value_v4` | 29 | 29 | 15/29 (52%) | -2.03 | -2.03 | -0.070 | 2.32 | 0 |
| `vol_breakout_inverse` | 98 | 261 | 49/98 (50%) | -2.16 | -0.20 | -0.008 | 5.45 | 6 |
| `edge_mean_reversion` | 86 | 862 | 32/86 (37%) | -3.12 | -6.12 | -0.004 | 3.61 | 3 |
| `trend_following_inverse` | 100 | 1002 | 32/100 (32%) | -3.58 | -8.58 | -0.004 | 4.95 | 0 |
| `edge_trend_following_inverse` | 75 | 491 | 24/75 (32%) | -4.11 | -4.11 | -0.008 | 4.47 | 0 |
| `edge_trend_following` | 71 | 478 | 16/71 (23%) | -5.99 | -6.01 | -0.013 | 5.99 | 4 |
| `edge_momentum` | 84 | 827 | 23/84 (27%) | -6.62 | -9.63 | -0.008 | 6.69 | 24 |
| `edge_mean_reversion_inverse` | 84 | 758 | 26/84 (31%) | -8.43 | -7.44 | -0.011 | 8.78 | 17 |
| `edge_momentum_inverse` | 93 | 1042 | 30/93 (32%) | -9.07 | -7.10 | -0.009 | 9.53 | 11 |
| `momentum` | 97 | 1642 | 36/97 (37%) | -10.77 | -13.81 | -0.007 | 11.59 | 29 |
| `mean_reversion` | 100 | 1667 | 41/100 (41%) | -11.39 | -12.41 | -0.007 | 12.03 | 16 |
| `mean_reversion_inverse` | 96 | 1371 | 30/96 (31%) | -12.19 | -13.21 | -0.009 | 12.39 | 31 |
| `trend_following` | 99 | 984 | 24/99 (24%) | -13.91 | -10.96 | -0.014 | 14.10 | 10 |
| `momentum_inverse` | 100 | 1944 | 32/100 (32%) | -15.49 | -15.53 | -0.008 | 16.41 | 15 |

### Last run (33 markets, `run-20261221-1541.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `vol_breakout` | 29 | 69 | 16/29 (55%) | +3.27 | +1.25 | +0.047 | 1.09 | 9 |
| `fair_value_v2` | 17 | 17 | 11/17 (65%) | +3.03 | +1.01 | +0.178 | 0.99 | 1 |
| `late_lockin` | 8 | 8 | 7/8 (88%) | +2.06 | +0.04 | +0.257 | 0.92 | 0 |
| `late_lockin_no` | 3 | 3 | 3/3 (100%) | +1.86 | +0.86 | +0.620 | 0.00 | 2 |
| `fair_value_no` | 14 | 14 | 8/14 (57%) | +1.79 | -2.21 | +0.128 | 0.69 | 8 |
| `fair_value_v2_no` | 15 | 15 | 8/15 (53%) | +1.26 | -1.75 | +0.084 | 1.04 | 1 |
| `fair_value_v3_no` | 9 | 9 | 6/9 (67%) | +1.16 | -1.84 | +0.129 | 0.71 | 0 |
| `fair_value_v3` | 11 | 11 | 8/11 (73%) | +1.15 | +0.13 | +0.104 | 1.01 | 0 |
| `cheap_reversal_no` | 4 | 4 | 2/4 (50%) | +1.09 | +0.09 | +0.273 | 0.05 | 4 |
| `dip_bump_no` | 25 | 25 | 21/25 (84%) | +0.80 | +0.80 | +0.032 | 0.32 | 0 |
| `edge_mean_reversion` | 27 | 236 | 13/27 (48%) | +0.49 | -1.51 | +0.002 | 0.95 | 3 |
| `fair_value` | 21 | 21 | 11/21 (52%) | +0.28 | -0.74 | +0.013 | 2.96 | 3 |
| `fair_value_v4_no` | 9 | 9 | 6/9 (67%) | +0.14 | +0.14 | +0.015 | 0.82 | 0 |
| `cheap_reversal` | 6 | 6 | 2/6 (33%) | -0.11 | -0.11 | -0.018 | 0.38 | 4 |
| `trend_following_inverse` | 33 | 326 | 10/33 (30%) | -0.20 | -3.20 | -0.001 | 2.05 | 0 |
| `dip_bump_turn` | 10 | 10 | 5/10 (50%) | -0.46 | -0.46 | -0.046 | 0.66 | 0 |
| `fair_value_v4` | 11 | 11 | 6/11 (55%) | -0.55 | -0.55 | -0.050 | 1.06 | 0 |
| `dip_bump_turn_no` | 12 | 12 | 5/12 (42%) | -0.70 | -0.70 | -0.058 | 0.70 | 0 |
| `dip_bump` | 20 | 20 | 13/20 (65%) | -1.08 | -1.08 | -0.054 | 1.40 | 0 |
| `edge_momentum` | 21 | 94 | 4/21 (19%) | -1.55 | -1.55 | -0.017 | 1.63 | 24 |
| `edge_mean_reversion_inverse` | 25 | 132 | 5/25 (20%) | -1.62 | -1.62 | -0.012 | 1.65 | 17 |
| `edge_trend_following_inverse` | 27 | 167 | 9/27 (33%) | -1.79 | -1.79 | -0.011 | 1.86 | 0 |
| `mean_reversion_inverse` | 29 | 144 | 6/29 (21%) | -1.80 | -1.80 | -0.013 | 1.80 | 31 |
| `edge_trend_following` | 23 | 154 | 4/23 (17%) | -1.96 | -1.96 | -0.013 | 1.99 | 4 |
| `edge_momentum_inverse` | 30 | 309 | 14/30 (47%) | -2.00 | -3.00 | -0.006 | 2.22 | 11 |
| `vol_breakout_inverse` | 32 | 80 | 14/32 (44%) | -2.10 | -3.10 | -0.026 | 3.64 | 6 |
| `momentum_inverse` | 33 | 552 | 14/33 (42%) | -2.21 | -5.21 | -0.004 | 2.95 | 15 |
| `momentum` | 30 | 250 | 8/30 (27%) | -2.39 | -2.39 | -0.010 | 2.94 | 29 |
| `mean_reversion` | 33 | 440 | 16/33 (48%) | -2.79 | -4.79 | -0.006 | 3.64 | 16 |
| `trend_following` | 32 | 308 | 5/32 (16%) | -4.27 | -3.28 | -0.014 | 4.49 | 10 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
