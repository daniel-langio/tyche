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

**23 runs, 727 markets observed** (2026-12-20 22:21 UTC to 2026-12-29 04:20 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (727 markets, 23 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 290 | 290 | 155/290 (53%) | +31.38 | +5.86 | +0.108 | 4.89 | 41 |
| `late_lockin_no` | 56 | 56 | 51/56 (91%) | +26.71 | +1.91 | +0.477 | 0.85 | 20 |
| `late_lockin` | 69 | 69 | 63/69 (91%) | +25.49 | -0.61 | +0.369 | 0.92 | 17 |
| `fair_value` | 398 | 398 | 184/398 (46%) | +25.33 | -6.25 | +0.064 | 6.77 | 91 |
| `fair_value_v2_no` | 296 | 296 | 152/296 (51%) | +24.93 | -5.93 | +0.084 | 3.66 | 50 |
| `cheap_reversal_no` | 143 | 143 | 53/143 (37%) | +20.82 | -1.18 | +0.146 | 0.91 | 33 |
| `fair_value_no` | 382 | 382 | 172/382 (45%) | +20.21 | -10.69 | +0.053 | 4.15 | 114 |
| `fair_value_v3` | 185 | 185 | 120/185 (65%) | +19.73 | +4.25 | +0.107 | 4.26 | 18 |
| `cheap_reversal` | 147 | 147 | 46/147 (31%) | +16.97 | -7.03 | +0.115 | 1.63 | 34 |
| `fair_value_v3_no` | 183 | 183 | 116/183 (63%) | +15.32 | -5.50 | +0.084 | 4.04 | 24 |
| `vol_breakout` | 643 | 1368 | 285/643 (44%) | +7.09 | -13.03 | +0.005 | 4.88 | 218 |
| `fair_value_v4` | 185 | 185 | 110/185 (59%) | -3.59 | -3.59 | -0.019 | 4.94 | 17 |
| `fair_value_v4_no` | 183 | 183 | 106/183 (58%) | -3.68 | -3.68 | -0.020 | 5.43 | 23 |
| `dip_bump_turn_no` | 219 | 219 | 119/219 (54%) | -4.58 | -4.58 | -0.021 | 5.11 | 1 |
| `dip_bump_turn` | 228 | 228 | 136/228 (60%) | -4.67 | -4.67 | -0.021 | 5.25 | 1 |
| `vol_breakout_inverse` | 707 | 1612 | 357/707 (50%) | -5.33 | -12.42 | -0.003 | 10.55 | 101 |
| `dip_bump` | 490 | 490 | 344/490 (70%) | -6.41 | -6.41 | -0.013 | 7.37 | 5 |
| `dip_bump_no` | 489 | 489 | 339/489 (69%) | -8.44 | -8.44 | -0.017 | 9.69 | 4 |
| `edge_mean_reversion` | 609 | 5283 | 264/609 (43%) | -12.87 | -38.87 | -0.002 | 18.11 | 61 |
| `edge_trend_following_inverse` | 536 | 3185 | 198/536 (37%) | -23.90 | -23.90 | -0.007 | 24.20 | 0 |
| `edge_momentum` | 535 | 3478 | 160/535 (30%) | -24.55 | -30.56 | -0.007 | 26.66 | 371 |
| `edge_trend_following` | 510 | 3038 | 136/510 (27%) | -31.82 | -32.86 | -0.011 | 31.88 | 51 |
| `edge_mean_reversion_inverse` | 575 | 3666 | 184/575 (32%) | -33.50 | -33.52 | -0.009 | 35.07 | 326 |
| `trend_following_inverse` | 725 | 7078 | 245/725 (34%) | -39.19 | -60.19 | -0.005 | 39.50 | 0 |
| `edge_momentum_inverse` | 638 | 6156 | 263/638 (41%) | -45.92 | -43.94 | -0.007 | 46.15 | 201 |
| `mean_reversion_inverse` | 646 | 5406 | 181/646 (28%) | -46.48 | -53.24 | -0.009 | 46.68 | 559 |
| `momentum` | 666 | 6418 | 222/666 (33%) | -47.25 | -52.29 | -0.007 | 48.27 | 549 |
| `momentum_inverse` | 727 | 11817 | 312/727 (43%) | -56.12 | -85.88 | -0.005 | 56.54 | 313 |
| `mean_reversion` | 722 | 10132 | 306/722 (42%) | -58.71 | -75.75 | -0.006 | 58.89 | 334 |
| `trend_following` | 714 | 6911 | 178/714 (25%) | -83.13 | -70.25 | -0.012 | 83.33 | 118 |

### Last run (33 markets, `run-20261228-2238.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value` | 14 | 14 | 9/14 (64%) | +3.33 | +1.32 | +0.238 | 0.70 | 3 |
| `fair_value_v2` | 12 | 12 | 7/12 (58%) | +2.64 | +1.63 | +0.220 | 0.79 | 1 |
| `fair_value_v3` | 7 | 7 | 6/7 (86%) | +2.29 | +0.29 | +0.327 | 0.48 | 1 |
| `vol_breakout` | 28 | 56 | 17/28 (61%) | +2.04 | +1.03 | +0.036 | 0.77 | 13 |
| `late_lockin_no` | 2 | 2 | 2/2 (100%) | +2.00 | -0.00 | +0.998 | 0.00 | 1 |
| `edge_momentum` | 25 | 144 | 12/25 (48%) | +1.95 | +0.95 | +0.013 | 0.32 | 12 |
| `cheap_reversal_no` | 12 | 12 | 4/12 (33%) | +1.59 | -0.41 | +0.132 | 0.37 | 0 |
| `fair_value_v3_no` | 9 | 9 | 6/9 (67%) | +1.34 | +0.34 | +0.149 | 0.73 | 0 |
| `cheap_reversal` | 4 | 4 | 2/4 (50%) | +1.11 | +0.11 | +0.279 | 0.08 | 1 |
| `late_lockin` | 2 | 2 | 2/2 (100%) | +1.03 | +0.03 | +0.514 | 0.00 | 0 |
| `edge_mean_reversion_inverse` | 25 | 124 | 9/25 (36%) | +0.75 | +0.75 | +0.006 | 0.35 | 13 |
| `fair_value_v4_no` | 9 | 9 | 6/9 (67%) | +0.65 | +0.65 | +0.072 | 0.63 | 0 |
| `momentum` | 30 | 271 | 13/30 (43%) | -0.18 | -1.18 | -0.001 | 1.52 | 25 |
| `fair_value_v2_no` | 19 | 19 | 6/19 (32%) | -0.26 | -2.26 | -0.013 | 1.35 | 1 |
| `fair_value_v4` | 7 | 7 | 4/7 (57%) | -0.32 | -0.32 | -0.045 | 1.19 | 1 |
| `dip_bump_turn` | 6 | 6 | 3/6 (50%) | -0.32 | -0.32 | -0.053 | 0.38 | 0 |
| `edge_trend_following` | 20 | 102 | 8/20 (40%) | -0.39 | -0.39 | -0.004 | 0.47 | 2 |
| `dip_bump` | 18 | 18 | 11/18 (61%) | -0.80 | -0.80 | -0.044 | 1.05 | 0 |
| `edge_mean_reversion` | 27 | 155 | 12/27 (44%) | -1.18 | -2.18 | -0.008 | 1.67 | 2 |
| `fair_value_no` | 23 | 23 | 6/23 (26%) | -1.30 | -2.31 | -0.056 | 2.28 | 2 |
| `dip_bump_turn_no` | 15 | 15 | 4/15 (27%) | -1.51 | -1.51 | -0.100 | 1.51 | 0 |
| `mean_reversion_inverse` | 29 | 247 | 7/29 (24%) | -1.71 | -1.71 | -0.007 | 1.71 | 23 |
| `dip_bump_no` | 25 | 25 | 14/25 (56%) | -1.92 | -1.92 | -0.077 | 2.06 | 0 |
| `edge_trend_following_inverse` | 22 | 110 | 6/22 (27%) | -2.21 | -2.21 | -0.020 | 2.29 | 0 |
| `trend_following` | 31 | 265 | 11/31 (35%) | -2.21 | -1.22 | -0.008 | 2.42 | 6 |
| `mean_reversion` | 33 | 381 | 17/33 (52%) | -3.37 | -4.37 | -0.009 | 3.64 | 23 |
| `vol_breakout_inverse` | 32 | 76 | 12/32 (38%) | -3.74 | -2.75 | -0.049 | 4.91 | 4 |
| `trend_following_inverse` | 33 | 283 | 7/33 (21%) | -4.67 | -5.67 | -0.017 | 5.37 | 0 |
| `edge_momentum_inverse` | 29 | 213 | 7/29 (24%) | -5.91 | -5.91 | -0.028 | 5.98 | 7 |
| `momentum_inverse` | 33 | 507 | 11/33 (33%) | -6.59 | -8.59 | -0.013 | 8.03 | 13 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
