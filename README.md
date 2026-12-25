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

**13 runs, 397 markets observed** (2026-12-20 22:21 UTC to 2026-12-25 12:05 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (397 markets, 13 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 139 | 139 | 81/139 (58%) | +23.00 | +3.90 | +0.166 | 2.14 | 23 |
| `late_lockin` | 40 | 40 | 38/40 (95%) | +15.99 | -0.08 | +0.400 | 0.92 | 8 |
| `fair_value` | 203 | 203 | 97/203 (48%) | +15.48 | -2.67 | +0.076 | 2.96 | 46 |
| `fair_value_v3` | 89 | 89 | 62/89 (70%) | +15.03 | +2.94 | +0.169 | 1.37 | 8 |
| `late_lockin_no` | 28 | 28 | 24/28 (86%) | +11.60 | +0.57 | +0.414 | 0.85 | 13 |
| `cheap_reversal_no` | 75 | 75 | 31/75 (41%) | +11.13 | +1.13 | +0.148 | 0.68 | 20 |
| `fair_value_v2_no` | 148 | 148 | 73/148 (49%) | +10.74 | -4.34 | +0.073 | 3.57 | 22 |
| `fair_value_no` | 196 | 196 | 86/196 (44%) | +9.40 | -7.71 | +0.048 | 3.50 | 61 |
| `cheap_reversal` | 83 | 83 | 22/83 (27%) | +5.26 | -5.74 | +0.063 | 1.63 | 17 |
| `fair_value_v3_no` | 84 | 84 | 51/84 (61%) | +5.11 | -4.95 | +0.061 | 2.00 | 9 |
| `vol_breakout_inverse` | 389 | 943 | 203/389 (52%) | +3.29 | +0.24 | +0.004 | 6.15 | 52 |
| `edge_mean_reversion` | 321 | 2870 | 145/321 (45%) | +1.27 | -11.73 | +0.000 | 4.07 | 30 |
| `vol_breakout` | 359 | 813 | 159/359 (44%) | +0.13 | -11.96 | +0.000 | 4.88 | 110 |
| `dip_bump` | 265 | 265 | 192/265 (72%) | -1.10 | -1.10 | -0.004 | 3.62 | 2 |
| `fair_value_v4_no` | 84 | 84 | 49/84 (58%) | -1.46 | -1.46 | -0.017 | 3.62 | 9 |
| `dip_bump_turn_no` | 125 | 125 | 74/125 (59%) | -1.56 | -1.56 | -0.013 | 2.30 | 0 |
| `dip_bump_turn` | 126 | 126 | 76/126 (60%) | -2.42 | -2.42 | -0.019 | 2.90 | 0 |
| `dip_bump_no` | 265 | 265 | 183/265 (69%) | -3.24 | -3.24 | -0.012 | 4.85 | 2 |
| `fair_value_v4` | 89 | 89 | 48/89 (54%) | -4.94 | -4.94 | -0.056 | 4.94 | 8 |
| `edge_trend_following_inverse` | 284 | 1821 | 101/284 (36%) | -13.10 | -13.10 | -0.007 | 13.40 | 0 |
| `edge_momentum` | 281 | 1833 | 84/281 (30%) | -14.63 | -17.64 | -0.008 | 14.63 | 209 |
| `edge_trend_following` | 263 | 1678 | 62/263 (24%) | -18.85 | -19.88 | -0.011 | 18.88 | 32 |
| `trend_following_inverse` | 397 | 3987 | 137/397 (35%) | -19.01 | -31.01 | -0.005 | 19.33 | 0 |
| `edge_momentum_inverse` | 342 | 3489 | 142/342 (42%) | -20.29 | -16.31 | -0.006 | 21.16 | 105 |
| `mean_reversion` | 396 | 5691 | 175/396 (44%) | -20.91 | -28.95 | -0.004 | 20.91 | 166 |
| `edge_mean_reversion_inverse` | 307 | 1911 | 95/307 (31%) | -22.31 | -21.33 | -0.012 | 23.04 | 169 |
| `momentum` | 363 | 3532 | 132/363 (36%) | -24.22 | -26.26 | -0.007 | 24.48 | 299 |
| `momentum_inverse` | 397 | 6698 | 171/397 (43%) | -28.96 | -42.01 | -0.004 | 29.73 | 155 |
| `mean_reversion_inverse` | 348 | 2900 | 87/348 (25%) | -31.14 | -33.16 | -0.011 | 31.64 | 293 |
| `trend_following` | 388 | 3818 | 98/388 (25%) | -48.88 | -42.97 | -0.013 | 49.02 | 71 |

### Last run (33 markets, `run-20261225-0621.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `late_lockin_no` | 4 | 4 | 4/4 (100%) | +3.17 | +0.17 | +0.793 | 0.00 | 2 |
| `fair_value_no` | 16 | 16 | 8/16 (50%) | +2.57 | -0.44 | +0.161 | 1.31 | 6 |
| `vol_breakout_inverse` | 33 | 77 | 19/33 (58%) | +2.47 | +0.47 | +0.032 | 0.62 | 5 |
| `fair_value_v2_no` | 15 | 15 | 8/15 (53%) | +2.45 | -1.55 | +0.163 | 1.34 | 1 |
| `fair_value_v3_no` | 7 | 7 | 6/7 (86%) | +2.19 | +0.19 | +0.313 | 0.51 | 0 |
| `cheap_reversal_no` | 9 | 9 | 3/9 (33%) | +1.22 | -0.79 | +0.135 | 0.68 | 5 |
| `late_lockin` | 1 | 1 | 1/1 (100%) | +1.00 | -0.00 | +0.999 | 0.00 | 0 |
| `cheap_reversal` | 5 | 5 | 1/5 (20%) | +0.55 | -0.45 | +0.110 | 0.44 | 2 |
| `fair_value` | 9 | 9 | 3/9 (33%) | +0.06 | -0.94 | +0.007 | 1.70 | 8 |
| `dip_bump` | 18 | 18 | 13/18 (72%) | -0.01 | -0.01 | -0.001 | 0.38 | 1 |
| `edge_momentum` | 20 | 84 | 11/20 (55%) | -0.20 | -0.20 | -0.002 | 0.57 | 23 |
| `dip_bump_turn_no` | 10 | 10 | 4/10 (40%) | -0.29 | -0.29 | -0.029 | 0.39 | 0 |
| `momentum_inverse` | 33 | 585 | 16/33 (48%) | -0.39 | -4.39 | -0.001 | 2.18 | 13 |
| `edge_trend_following` | 18 | 130 | 7/18 (39%) | -0.43 | -0.43 | -0.003 | 0.53 | 4 |
| `dip_bump_turn` | 6 | 6 | 3/6 (50%) | -0.51 | -0.51 | -0.085 | 0.70 | 0 |
| `fair_value_v3` | 7 | 7 | 3/7 (43%) | -0.55 | -1.55 | -0.079 | 1.37 | 1 |
| `fair_value_v4_no` | 7 | 7 | 3/7 (43%) | -0.77 | -0.77 | -0.110 | 0.95 | 0 |
| `vol_breakout` | 29 | 63 | 13/29 (45%) | -0.84 | -1.84 | -0.013 | 1.54 | 15 |
| `mean_reversion_inverse` | 32 | 210 | 9/32 (28%) | -0.89 | -1.89 | -0.004 | 2.18 | 29 |
| `edge_momentum_inverse` | 26 | 270 | 12/26 (46%) | -0.90 | -0.90 | -0.003 | 1.53 | 13 |
| `fair_value_v2` | 9 | 9 | 3/9 (33%) | -0.95 | -1.95 | -0.106 | 1.70 | 2 |
| `edge_mean_reversion_inverse` | 23 | 113 | 7/23 (30%) | -1.00 | -1.00 | -0.009 | 1.40 | 15 |
| `dip_bump_no` | 25 | 25 | 16/25 (64%) | -1.22 | -1.22 | -0.049 | 1.75 | 0 |
| `momentum` | 27 | 194 | 13/27 (48%) | -1.28 | -0.28 | -0.007 | 1.28 | 31 |
| `fair_value_v4` | 7 | 7 | 2/7 (29%) | -1.49 | -1.49 | -0.213 | 1.49 | 1 |
| `trend_following_inverse` | 33 | 313 | 6/33 (18%) | -1.77 | -3.77 | -0.006 | 2.34 | 0 |
| `edge_mean_reversion` | 25 | 184 | 8/25 (32%) | -1.81 | -1.81 | -0.010 | 2.01 | 2 |
| `edge_trend_following_inverse` | 21 | 126 | 2/21 (10%) | -2.03 | -2.03 | -0.016 | 2.03 | 0 |
| `mean_reversion` | 33 | 432 | 12/33 (36%) | -2.43 | -2.43 | -0.006 | 2.75 | 17 |
| `trend_following` | 32 | 293 | 12/32 (38%) | -2.83 | -1.83 | -0.010 | 2.97 | 9 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
