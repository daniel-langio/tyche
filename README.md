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

**24 runs, 760 markets observed** (2026-12-20 22:21 UTC to 2026-12-29 13:05 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (760 markets, 24 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 302 | 302 | 161/302 (53%) | +33.29 | +5.76 | +0.110 | 4.89 | 42 |
| `late_lockin` | 72 | 72 | 66/72 (92%) | +27.58 | +0.47 | +0.383 | 0.92 | 17 |
| `fair_value` | 415 | 415 | 192/415 (46%) | +27.57 | -6.02 | +0.066 | 6.77 | 95 |
| `fair_value_v2_no` | 311 | 311 | 161/311 (52%) | +27.31 | -3.58 | +0.088 | 3.66 | 50 |
| `late_lockin_no` | 57 | 57 | 52/57 (91%) | +27.10 | +2.29 | +0.475 | 0.85 | 22 |
| `fair_value_no` | 401 | 401 | 182/401 (45%) | +22.47 | -8.47 | +0.056 | 4.15 | 116 |
| `cheap_reversal_no` | 148 | 148 | 53/148 (36%) | +20.50 | -1.50 | +0.139 | 0.91 | 34 |
| `fair_value_v3` | 192 | 192 | 124/192 (65%) | +20.15 | +3.66 | +0.105 | 4.26 | 19 |
| `cheap_reversal` | 157 | 157 | 50/157 (32%) | +18.99 | -7.01 | +0.121 | 1.63 | 36 |
| `fair_value_v3_no` | 194 | 194 | 124/194 (64%) | +17.12 | -3.73 | +0.088 | 4.04 | 24 |
| `vol_breakout` | 672 | 1435 | 299/672 (44%) | +7.12 | -14.00 | +0.005 | 4.88 | 224 |
| `fair_value_v4_no` | 194 | 194 | 112/194 (58%) | -4.15 | -4.15 | -0.021 | 5.43 | 23 |
| `dip_bump_turn` | 242 | 242 | 146/242 (60%) | -4.46 | -4.46 | -0.018 | 5.25 | 1 |
| `vol_breakout_inverse` | 738 | 1681 | 374/738 (51%) | -4.59 | -11.70 | -0.003 | 11.73 | 107 |
| `fair_value_v4` | 192 | 192 | 112/192 (58%) | -4.91 | -4.91 | -0.026 | 4.94 | 18 |
| `dip_bump_turn_no` | 225 | 225 | 121/225 (54%) | -5.01 | -5.01 | -0.022 | 5.53 | 1 |
| `dip_bump` | 517 | 517 | 366/517 (71%) | -5.98 | -5.98 | -0.012 | 7.58 | 5 |
| `dip_bump_no` | 511 | 511 | 352/511 (69%) | -9.17 | -9.17 | -0.018 | 10.42 | 5 |
| `edge_mean_reversion` | 637 | 5553 | 275/637 (43%) | -13.79 | -41.79 | -0.003 | 19.40 | 64 |
| `edge_trend_following_inverse` | 557 | 3355 | 208/557 (37%) | -24.23 | -24.23 | -0.007 | 24.94 | 0 |
| `edge_momentum` | 561 | 3661 | 166/561 (30%) | -25.60 | -31.61 | -0.007 | 26.66 | 385 |
| `edge_mean_reversion_inverse` | 601 | 3831 | 195/601 (32%) | -33.23 | -33.26 | -0.009 | 35.07 | 344 |
| `edge_trend_following` | 531 | 3204 | 141/531 (27%) | -34.31 | -35.35 | -0.011 | 34.36 | 54 |
| `trend_following_inverse` | 757 | 7399 | 258/757 (34%) | -39.40 | -61.40 | -0.005 | 40.04 | 0 |
| `mean_reversion_inverse` | 676 | 5648 | 194/676 (29%) | -46.45 | -53.22 | -0.008 | 47.45 | 587 |
| `momentum` | 695 | 6676 | 234/695 (34%) | -48.54 | -53.58 | -0.007 | 49.36 | 575 |
| `edge_momentum_inverse` | 665 | 6447 | 273/665 (41%) | -48.60 | -46.62 | -0.007 | 48.83 | 209 |
| `momentum_inverse` | 760 | 12327 | 327/760 (43%) | -58.17 | -88.92 | -0.005 | 58.35 | 328 |
| `mean_reversion` | 755 | 10601 | 319/755 (42%) | -62.45 | -81.49 | -0.006 | 62.92 | 349 |
| `trend_following` | 746 | 7242 | 185/746 (25%) | -89.15 | -75.27 | -0.012 | 89.17 | 123 |

### Last run (33 markets, `run-20261229-0720.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2_no` | 15 | 15 | 9/15 (60%) | +2.38 | +2.35 | +0.159 | 1.21 | 0 |
| `fair_value_no` | 19 | 19 | 10/19 (53%) | +2.25 | +2.22 | +0.119 | 1.22 | 2 |
| `fair_value` | 17 | 17 | 8/17 (47%) | +2.24 | +0.23 | +0.132 | 1.39 | 4 |
| `late_lockin` | 3 | 3 | 3/3 (100%) | +2.09 | +1.08 | +0.698 | 0.00 | 0 |
| `cheap_reversal` | 10 | 10 | 4/10 (40%) | +2.02 | +0.02 | +0.202 | 0.27 | 2 |
| `fair_value_v2` | 12 | 12 | 6/12 (50%) | +1.91 | -0.10 | +0.159 | 1.28 | 1 |
| `fair_value_v3_no` | 11 | 11 | 8/11 (73%) | +1.80 | +1.77 | +0.164 | 0.82 | 0 |
| `vol_breakout_inverse` | 31 | 69 | 17/31 (55%) | +0.74 | +0.72 | +0.011 | 1.33 | 6 |
| `dip_bump` | 27 | 27 | 22/27 (81%) | +0.43 | +0.43 | +0.016 | 0.43 | 0 |
| `fair_value_v3` | 7 | 7 | 4/7 (57%) | +0.42 | -0.59 | +0.060 | 1.19 | 1 |
| `late_lockin_no` | 1 | 1 | 1/1 (100%) | +0.39 | +0.38 | +0.390 | 0.00 | 2 |
| `edge_mean_reversion_inverse` | 26 | 165 | 11/26 (42%) | +0.27 | +0.26 | +0.002 | 0.48 | 18 |
| `dip_bump_turn` | 14 | 14 | 10/14 (71%) | +0.21 | +0.21 | +0.015 | 0.35 | 0 |
| `vol_breakout` | 29 | 67 | 14/29 (48%) | +0.03 | -0.97 | +0.000 | 2.04 | 6 |
| `mean_reversion_inverse` | 30 | 242 | 13/30 (43%) | +0.03 | +0.03 | +0.000 | 0.78 | 28 |
| `trend_following_inverse` | 32 | 321 | 13/32 (41%) | -0.21 | -1.21 | -0.001 | 1.01 | 0 |
| `cheap_reversal_no` | 5 | 5 | 0/5 (0%) | -0.33 | -0.33 | -0.065 | 0.33 | 1 |
| `edge_trend_following_inverse` | 21 | 170 | 10/21 (48%) | -0.33 | -0.33 | -0.002 | 0.74 | 0 |
| `dip_bump_turn_no` | 6 | 6 | 2/6 (33%) | -0.43 | -0.43 | -0.071 | 0.43 | 0 |
| `fair_value_v4_no` | 11 | 11 | 6/11 (55%) | -0.47 | -0.47 | -0.043 | 1.27 | 0 |
| `dip_bump_no` | 22 | 22 | 13/22 (59%) | -0.73 | -0.73 | -0.033 | 0.87 | 1 |
| `edge_mean_reversion` | 28 | 270 | 11/28 (39%) | -0.92 | -2.92 | -0.003 | 1.82 | 3 |
| `edge_momentum` | 26 | 183 | 6/26 (23%) | -1.05 | -1.05 | -0.006 | 1.70 | 14 |
| `momentum` | 29 | 258 | 12/29 (41%) | -1.29 | -1.29 | -0.005 | 1.99 | 26 |
| `fair_value_v4` | 7 | 7 | 2/7 (29%) | -1.32 | -1.32 | -0.188 | 1.75 | 1 |
| `momentum_inverse` | 33 | 510 | 15/33 (45%) | -2.04 | -3.04 | -0.004 | 2.47 | 15 |
| `edge_trend_following` | 21 | 166 | 5/21 (24%) | -2.49 | -2.49 | -0.015 | 2.55 | 3 |
| `edge_momentum_inverse` | 27 | 291 | 10/27 (37%) | -2.68 | -2.68 | -0.009 | 2.68 | 8 |
| `mean_reversion` | 33 | 469 | 13/33 (39%) | -3.74 | -5.74 | -0.008 | 4.66 | 15 |
| `trend_following` | 32 | 331 | 7/32 (22%) | -6.02 | -5.02 | -0.018 | 6.04 | 5 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
