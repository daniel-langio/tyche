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

**28 runs, 892 markets observed** (2026-12-20 22:21 UTC to 2026-12-31 12:25 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (300 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (892 markets, 28 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 345 | 345 | 181/345 (52%) | +34.41 | +0.86 | +0.100 | 4.89 | 53 |
| `late_lockin_no` | 69 | 69 | 60/69 (87%) | +30.82 | +1.01 | +0.447 | 0.85 | 24 |
| `fair_value_v2_no` | 363 | 363 | 185/363 (51%) | +30.66 | -7.26 | +0.085 | 3.66 | 61 |
| `fair_value_no` | 470 | 470 | 215/470 (46%) | +30.48 | -8.51 | +0.065 | 4.15 | 132 |
| `late_lockin` | 79 | 79 | 72/79 (91%) | +30.10 | -0.01 | +0.381 | 0.92 | 23 |
| `fair_value` | 485 | 485 | 220/485 (45%) | +28.29 | -9.33 | +0.058 | 6.77 | 110 |
| `cheap_reversal_no` | 182 | 182 | 68/182 (37%) | +24.82 | -1.18 | +0.136 | 0.92 | 40 |
| `cheap_reversal` | 181 | 181 | 57/181 (31%) | +21.47 | -7.53 | +0.119 | 1.63 | 38 |
| `fair_value_v3` | 219 | 219 | 141/219 (64%) | +21.17 | +1.67 | +0.097 | 4.26 | 27 |
| `fair_value_v3_no` | 223 | 223 | 142/223 (64%) | +19.54 | -4.34 | +0.088 | 4.04 | 26 |
| `vol_breakout` | 786 | 1663 | 346/786 (44%) | +7.58 | -16.55 | +0.005 | 4.88 | 270 |
| `vol_breakout_inverse` | 868 | 1962 | 447/868 (51%) | +1.30 | -12.81 | +0.001 | 11.73 | 125 |
| `early_stable` | 1 | 1 | 1/1 (100%) | +0.08 | +0.08 | +0.080 | 0.00 | 0 |
| `early_stable_inverse` | 1 | 1 | 0/1 (0%) | -0.10 | -0.10 | -0.100 | 0.10 | 0 |
| `fair_value_v4_no` | 223 | 223 | 131/223 (59%) | -3.79 | -3.79 | -0.017 | 5.88 | 25 |
| `dip_bump_turn_no` | 268 | 268 | 148/268 (55%) | -4.42 | -4.42 | -0.017 | 5.57 | 2 |
| `fair_value_v4` | 219 | 219 | 130/219 (59%) | -5.54 | -5.54 | -0.025 | 5.70 | 25 |
| `dip_bump_turn` | 268 | 268 | 159/268 (59%) | -6.00 | -6.00 | -0.022 | 6.34 | 1 |
| `dip_bump` | 593 | 593 | 410/593 (69%) | -8.43 | -8.43 | -0.014 | 9.51 | 6 |
| `dip_bump_no` | 608 | 608 | 412/608 (68%) | -12.94 | -12.94 | -0.021 | 14.42 | 7 |
| `edge_mean_reversion` | 741 | 6433 | 318/741 (43%) | -15.79 | -49.79 | -0.003 | 20.85 | 72 |
| `edge_momentum` | 648 | 4170 | 197/648 (30%) | -26.54 | -32.55 | -0.006 | 26.76 | 448 |
| `edge_trend_following_inverse` | 645 | 3837 | 240/645 (37%) | -27.62 | -27.62 | -0.007 | 27.92 | 0 |
| `edge_trend_following` | 615 | 3673 | 164/615 (27%) | -38.78 | -39.82 | -0.011 | 38.78 | 63 |
| `edge_mean_reversion_inverse` | 694 | 4371 | 220/694 (32%) | -40.24 | -40.26 | -0.009 | 41.03 | 408 |
| `trend_following_inverse` | 886 | 8620 | 304/886 (34%) | -41.62 | -69.62 | -0.005 | 43.08 | 0 |
| `mean_reversion_inverse` | 791 | 6556 | 225/791 (28%) | -53.35 | -62.11 | -0.008 | 53.70 | 694 |
| `momentum` | 810 | 7703 | 276/810 (34%) | -54.08 | -59.12 | -0.007 | 54.34 | 684 |
| `edge_momentum_inverse` | 773 | 7410 | 322/773 (42%) | -55.46 | -53.49 | -0.007 | 55.83 | 239 |
| `momentum_inverse` | 892 | 14428 | 383/892 (43%) | -68.15 | -104.91 | -0.005 | 69.89 | 389 |
| `mean_reversion` | 883 | 12391 | 378/883 (43%) | -72.09 | -96.14 | -0.006 | 72.52 | 411 |
| `trend_following` | 875 | 8508 | 214/875 (24%) | -106.95 | -89.09 | -0.013 | 106.95 | 139 |

### Last run (33 markets, `run-20261231-0642.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_no` | 19 | 19 | 11/19 (58%) | +3.44 | +1.42 | +0.181 | 0.70 | 3 |
| `vol_breakout_inverse` | 33 | 77 | 22/33 (67%) | +3.37 | +1.37 | +0.044 | 0.93 | 6 |
| `fair_value_v3_no` | 9 | 9 | 7/9 (78%) | +2.15 | +1.14 | +0.239 | 0.62 | 1 |
| `cheap_reversal_no` | 8 | 8 | 4/8 (50%) | +2.08 | +0.08 | +0.260 | 0.41 | 3 |
| `fair_value_v4_no` | 9 | 9 | 6/9 (67%) | +0.32 | +0.32 | +0.036 | 0.75 | 1 |
| `dip_bump_turn_no` | 7 | 7 | 4/7 (57%) | +0.31 | +0.31 | +0.045 | 0.07 | 0 |
| `late_lockin_no` | 2 | 2 | 1/2 (50%) | +0.03 | +0.03 | +0.015 | 0.00 | 1 |
| `late_lockin` | 1 | 1 | 1/1 (100%) | +0.02 | +0.02 | +0.020 | 0.00 | 2 |
| `dip_bump_turn` | 7 | 7 | 3/7 (43%) | -0.14 | -0.14 | -0.019 | 0.23 | 0 |
| `fair_value_v2_no` | 11 | 11 | 5/11 (45%) | -0.24 | -1.24 | -0.022 | 1.78 | 4 |
| `dip_bump` | 24 | 24 | 15/24 (62%) | -0.31 | -0.31 | -0.013 | 0.74 | 1 |
| `cheap_reversal` | 8 | 8 | 1/8 (12%) | -0.35 | -0.35 | -0.044 | 0.35 | 1 |
| `trend_following_inverse` | 33 | 321 | 11/33 (33%) | -0.41 | -2.41 | -0.001 | 1.60 | 0 |
| `edge_mean_reversion_inverse` | 24 | 114 | 9/24 (38%) | -0.45 | -0.45 | -0.004 | 0.92 | 19 |
| `dip_bump_no` | 20 | 20 | 12/20 (60%) | -0.79 | -0.79 | -0.040 | 1.11 | 1 |
| `edge_momentum` | 23 | 116 | 8/23 (35%) | -1.01 | -1.01 | -0.009 | 1.31 | 16 |
| `fair_value` | 18 | 18 | 6/18 (33%) | -1.13 | -0.14 | -0.063 | 2.68 | 4 |
| `fair_value_v4` | 7 | 7 | 3/7 (43%) | -1.24 | -1.24 | -0.177 | 1.86 | 2 |
| `mean_reversion_inverse` | 28 | 181 | 10/28 (36%) | -1.27 | -1.27 | -0.007 | 1.46 | 28 |
| `edge_trend_following` | 22 | 144 | 4/22 (18%) | -1.41 | -1.41 | -0.010 | 1.41 | 4 |
| `edge_trend_following_inverse` | 24 | 145 | 8/24 (33%) | -1.53 | -1.53 | -0.011 | 1.59 | 0 |
| `momentum_inverse` | 33 | 527 | 17/33 (52%) | -1.55 | -3.55 | -0.003 | 3.59 | 15 |
| `fair_value_v3` | 7 | 7 | 2/7 (29%) | -2.16 | -2.16 | -0.309 | 2.33 | 3 |
| `edge_momentum_inverse` | 27 | 260 | 13/27 (48%) | -2.22 | -2.22 | -0.009 | 2.36 | 8 |
| `momentum` | 29 | 222 | 7/29 (24%) | -2.45 | -2.45 | -0.011 | 2.56 | 28 |
| `vol_breakout` | 27 | 64 | 7/27 (26%) | -3.23 | -3.23 | -0.051 | 3.52 | 13 |
| `edge_mean_reversion` | 27 | 228 | 6/27 (22%) | -3.50 | -3.50 | -0.015 | 3.68 | 3 |
| `fair_value_v2` | 10 | 10 | 1/10 (10%) | -3.75 | -3.75 | -0.375 | 3.82 | 5 |
| `trend_following` | 33 | 332 | 6/33 (18%) | -5.27 | -3.28 | -0.016 | 5.27 | 4 |
| `mean_reversion` | 33 | 439 | 11/33 (33%) | -7.06 | -6.06 | -0.016 | 7.50 | 15 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
