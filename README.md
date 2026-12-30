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

**26 runs, 826 markets observed** (2026-12-20 22:21 UTC to 2026-12-30 12:25 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (300 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (826 markets, 26 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 326 | 326 | 175/326 (54%) | +36.17 | +5.63 | +0.111 | 4.89 | 47 |
| `late_lockin_no` | 62 | 62 | 55/62 (89%) | +29.47 | +1.66 | +0.475 | 0.85 | 23 |
| `fair_value_v2_no` | 339 | 339 | 173/339 (51%) | +28.24 | -5.67 | +0.083 | 3.66 | 55 |
| `late_lockin` | 75 | 75 | 68/75 (91%) | +27.99 | -0.12 | +0.373 | 0.92 | 21 |
| `fair_value` | 451 | 451 | 207/451 (46%) | +27.85 | -8.75 | +0.062 | 6.77 | 104 |
| `fair_value_no` | 431 | 431 | 194/431 (45%) | +23.37 | -10.60 | +0.054 | 4.15 | 126 |
| `fair_value_v3` | 208 | 208 | 136/208 (65%) | +22.60 | +4.10 | +0.109 | 4.26 | 24 |
| `cheap_reversal_no` | 165 | 165 | 58/165 (35%) | +22.12 | -1.87 | +0.134 | 0.92 | 36 |
| `cheap_reversal` | 167 | 167 | 53/167 (32%) | +20.06 | -7.94 | +0.120 | 1.63 | 37 |
| `fair_value_v3_no` | 209 | 209 | 132/209 (63%) | +17.13 | -5.73 | +0.082 | 4.04 | 25 |
| `vol_breakout` | 729 | 1538 | 324/729 (44%) | +10.03 | -13.10 | +0.006 | 4.88 | 248 |
| `vol_breakout_inverse` | 802 | 1816 | 408/802 (51%) | -3.18 | -13.29 | -0.002 | 11.73 | 113 |
| `dip_bump_turn_no` | 252 | 252 | 140/252 (56%) | -4.24 | -4.24 | -0.017 | 5.57 | 2 |
| `fair_value_v4` | 208 | 208 | 123/208 (59%) | -4.97 | -4.97 | -0.024 | 5.12 | 23 |
| `fair_value_v4_no` | 209 | 209 | 120/209 (57%) | -5.07 | -5.07 | -0.024 | 5.88 | 24 |
| `dip_bump_turn` | 254 | 254 | 151/254 (59%) | -5.54 | -5.54 | -0.022 | 5.89 | 1 |
| `dip_bump` | 553 | 553 | 385/553 (70%) | -7.95 | -7.95 | -0.014 | 8.77 | 5 |
| `dip_bump_no` | 562 | 562 | 384/562 (68%) | -10.64 | -10.64 | -0.019 | 12.17 | 5 |
| `edge_mean_reversion` | 689 | 6028 | 299/689 (43%) | -14.10 | -45.10 | -0.002 | 19.40 | 69 |
| `edge_trend_following_inverse` | 601 | 3571 | 222/601 (37%) | -25.57 | -25.57 | -0.007 | 25.93 | 0 |
| `edge_momentum` | 603 | 3958 | 183/603 (30%) | -25.60 | -31.62 | -0.006 | 26.66 | 412 |
| `edge_trend_following` | 574 | 3410 | 155/574 (27%) | -36.19 | -37.23 | -0.011 | 36.24 | 57 |
| `edge_mean_reversion_inverse` | 648 | 4156 | 207/648 (32%) | -36.92 | -36.95 | -0.009 | 37.38 | 373 |
| `trend_following_inverse` | 820 | 7973 | 280/820 (34%) | -39.64 | -64.63 | -0.005 | 40.16 | 0 |
| `mean_reversion_inverse` | 733 | 6151 | 207/733 (28%) | -50.77 | -59.53 | -0.008 | 51.27 | 639 |
| `edge_momentum_inverse` | 718 | 6926 | 297/718 (41%) | -50.93 | -48.96 | -0.007 | 51.48 | 224 |
| `momentum` | 752 | 7290 | 259/752 (34%) | -51.59 | -56.64 | -0.007 | 51.90 | 624 |
| `mean_reversion` | 818 | 11508 | 351/818 (43%) | -63.61 | -85.66 | -0.005 | 63.80 | 381 |
| `momentum_inverse` | 826 | 13337 | 353/826 (43%) | -63.65 | -96.41 | -0.005 | 64.13 | 360 |
| `trend_following` | 810 | 7840 | 200/810 (25%) | -97.89 | -82.03 | -0.013 | 97.89 | 129 |

### Last run (33 markets, `run-20261230-0644.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `vol_breakout` | 28 | 48 | 14/28 (50%) | +2.79 | +0.79 | +0.058 | 0.87 | 12 |
| `fair_value_v2_no` | 10 | 10 | 6/10 (60%) | +1.89 | +0.89 | +0.189 | 0.71 | 4 |
| `cheap_reversal` | 6 | 6 | 3/6 (50%) | +1.56 | -0.44 | +0.259 | 0.05 | 0 |
| `fair_value_no` | 15 | 15 | 6/15 (40%) | +1.11 | +0.11 | +0.074 | 0.80 | 5 |
| `fair_value_v2` | 11 | 11 | 7/11 (64%) | +1.11 | +0.10 | +0.101 | 1.15 | 2 |
| `dip_bump_turn_no` | 14 | 14 | 10/14 (71%) | +0.55 | +0.55 | +0.039 | 0.21 | 1 |
| `fair_value_v3` | 9 | 9 | 6/9 (67%) | +0.42 | -0.58 | +0.047 | 0.87 | 2 |
| `fair_value_v3_no` | 7 | 7 | 4/7 (57%) | +0.35 | -0.65 | +0.050 | 0.54 | 1 |
| `cheap_reversal_no` | 6 | 6 | 1/6 (17%) | +0.26 | +0.26 | +0.043 | 0.19 | 2 |
| `fair_value_v4_no` | 7 | 7 | 5/7 (71%) | +0.13 | +0.13 | +0.019 | 0.50 | 1 |
| `fair_value` | 19 | 19 | 8/19 (42%) | +0.09 | -0.92 | +0.005 | 2.51 | 6 |
| `late_lockin` | 2 | 2 | 1/2 (50%) | +0.04 | +0.04 | +0.021 | 0.00 | 2 |
| `edge_momentum` | 20 | 154 | 7/20 (35%) | +0.03 | +0.03 | +0.000 | 0.84 | 16 |
| `vol_breakout_inverse` | 33 | 62 | 18/33 (55%) | -0.68 | -1.68 | -0.011 | 1.94 | 4 |
| `edge_trend_following` | 26 | 106 | 7/26 (27%) | -0.77 | -0.77 | -0.007 | 0.91 | 2 |
| `fair_value_v4` | 9 | 9 | 5/9 (56%) | -0.86 | -0.86 | -0.096 | 1.21 | 2 |
| `dip_bump_no` | 26 | 26 | 17/26 (65%) | -0.86 | -0.86 | -0.033 | 1.24 | 0 |
| `dip_bump_turn` | 8 | 8 | 3/8 (38%) | -0.92 | -0.92 | -0.115 | 1.02 | 0 |
| `edge_mean_reversion` | 27 | 275 | 12/27 (44%) | -1.09 | -3.09 | -0.004 | 1.65 | 4 |
| `trend_following_inverse` | 32 | 297 | 10/32 (31%) | -1.13 | -2.13 | -0.004 | 1.34 | 0 |
| `edge_trend_following_inverse` | 27 | 110 | 7/27 (26%) | -1.33 | -1.33 | -0.012 | 1.39 | 0 |
| `dip_bump` | 19 | 19 | 10/19 (53%) | -1.43 | -1.43 | -0.075 | 1.61 | 0 |
| `edge_mean_reversion_inverse` | 25 | 190 | 8/25 (32%) | -1.50 | -1.50 | -0.008 | 1.63 | 17 |
| `edge_momentum_inverse` | 28 | 297 | 11/28 (39%) | -1.66 | -1.66 | -0.006 | 1.97 | 7 |
| `mean_reversion` | 30 | 481 | 15/30 (50%) | -1.96 | -3.96 | -0.004 | 2.57 | 17 |
| `mean_reversion_inverse` | 28 | 222 | 7/28 (25%) | -2.03 | -2.03 | -0.009 | 2.32 | 29 |
| `momentum_inverse` | 33 | 563 | 15/33 (45%) | -2.49 | -3.49 | -0.004 | 2.79 | 18 |
| `trend_following` | 32 | 321 | 6/32 (19%) | -3.45 | -3.45 | -0.011 | 3.45 | 2 |
| `momentum` | 28 | 334 | 8/28 (29%) | -3.48 | -3.48 | -0.010 | 3.52 | 23 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
