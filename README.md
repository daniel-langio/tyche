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

**15 runs, 463 markets observed** (2026-12-20 22:21 UTC to 2026-12-26 11:50 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (463 markets, 15 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 167 | 167 | 96/167 (57%) | +23.73 | +2.61 | +0.142 | 2.84 | 27 |
| `late_lockin` | 45 | 45 | 43/45 (96%) | +17.95 | -0.12 | +0.399 | 0.92 | 10 |
| `fair_value` | 245 | 245 | 116/245 (47%) | +17.45 | -4.72 | +0.071 | 3.23 | 54 |
| `fair_value_v3` | 112 | 112 | 76/112 (68%) | +15.15 | +2.04 | +0.135 | 2.74 | 10 |
| `fair_value_v2_no` | 180 | 180 | 91/180 (51%) | +15.13 | -0.97 | +0.084 | 3.57 | 27 |
| `fair_value_no` | 233 | 233 | 104/233 (45%) | +12.94 | -4.18 | +0.056 | 3.50 | 72 |
| `late_lockin_no` | 33 | 33 | 29/33 (88%) | +12.92 | +0.89 | +0.392 | 0.85 | 14 |
| `cheap_reversal_no` | 84 | 84 | 33/84 (39%) | +11.65 | +0.65 | +0.139 | 0.83 | 22 |
| `cheap_reversal` | 94 | 94 | 26/94 (28%) | +8.17 | -5.83 | +0.087 | 1.63 | 21 |
| `fair_value_v3_no` | 101 | 101 | 62/101 (61%) | +7.27 | -3.80 | +0.072 | 2.00 | 12 |
| `vol_breakout` | 421 | 926 | 189/421 (45%) | +1.65 | -12.44 | +0.002 | 4.88 | 130 |
| `vol_breakout_inverse` | 453 | 1065 | 233/453 (51%) | +0.47 | -0.59 | +0.000 | 6.15 | 64 |
| `fair_value_v4_no` | 101 | 101 | 60/101 (59%) | -1.62 | -1.62 | -0.016 | 3.62 | 12 |
| `edge_mean_reversion` | 381 | 3316 | 172/381 (45%) | -1.62 | -17.62 | -0.001 | 6.51 | 40 |
| `dip_bump` | 310 | 310 | 221/310 (71%) | -2.84 | -2.84 | -0.009 | 3.79 | 2 |
| `dip_bump_turn_no` | 144 | 144 | 83/144 (58%) | -2.89 | -2.89 | -0.020 | 3.51 | 0 |
| `fair_value_v4` | 112 | 112 | 65/112 (58%) | -2.93 | -2.93 | -0.026 | 4.94 | 9 |
| `dip_bump_turn` | 145 | 145 | 86/145 (59%) | -3.64 | -3.64 | -0.025 | 4.01 | 0 |
| `dip_bump_no` | 315 | 315 | 218/315 (69%) | -4.04 | -4.04 | -0.013 | 5.71 | 2 |
| `edge_momentum` | 333 | 2119 | 103/333 (31%) | -15.12 | -18.14 | -0.007 | 15.12 | 243 |
| `edge_trend_following_inverse` | 335 | 2078 | 124/335 (37%) | -16.53 | -16.53 | -0.008 | 17.05 | 0 |
| `edge_trend_following` | 311 | 1912 | 82/311 (26%) | -19.35 | -20.38 | -0.010 | 19.35 | 37 |
| `edge_momentum_inverse` | 402 | 3986 | 168/402 (42%) | -24.19 | -20.21 | -0.006 | 24.89 | 121 |
| `trend_following_inverse` | 463 | 4556 | 156/463 (34%) | -24.84 | -37.84 | -0.005 | 25.91 | 0 |
| `edge_mean_reversion_inverse` | 365 | 2270 | 108/365 (30%) | -26.54 | -25.56 | -0.012 | 26.87 | 200 |
| `momentum` | 424 | 4137 | 153/424 (36%) | -28.48 | -31.52 | -0.007 | 28.82 | 350 |
| `mean_reversion` | 462 | 6611 | 201/462 (44%) | -29.41 | -40.45 | -0.004 | 29.41 | 197 |
| `momentum_inverse` | 463 | 7711 | 196/463 (42%) | -34.46 | -47.51 | -0.004 | 34.77 | 187 |
| `mean_reversion_inverse` | 409 | 3386 | 102/409 (25%) | -36.84 | -38.86 | -0.011 | 37.04 | 346 |
| `trend_following` | 453 | 4383 | 123/453 (27%) | -51.78 | -44.88 | -0.012 | 51.78 | 78 |

### Last run (33 markets, `run-20261226-0608.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2_no` | 15 | 15 | 8/15 (53%) | +2.39 | +2.38 | +0.160 | 1.02 | 2 |
| `fair_value_v4` | 13 | 13 | 9/13 (69%) | +1.59 | +1.59 | +0.122 | 0.56 | 0 |
| `fair_value_no` | 16 | 16 | 7/16 (44%) | +1.51 | +2.51 | +0.095 | 1.02 | 7 |
| `cheap_reversal` | 9 | 9 | 2/9 (22%) | +1.32 | -0.68 | +0.146 | 0.29 | 1 |
| `fair_value_v3_no` | 8 | 8 | 5/8 (62%) | +1.10 | +1.09 | +0.138 | 1.00 | 1 |
| `late_lockin` | 2 | 2 | 2/2 (100%) | +1.03 | +0.03 | +0.515 | 0.00 | 0 |
| `late_lockin_no` | 3 | 3 | 3/3 (100%) | +0.26 | +0.26 | +0.087 | 0.00 | 0 |
| `fair_value_v4_no` | 8 | 8 | 5/8 (62%) | +0.25 | +0.25 | +0.031 | 0.68 | 1 |
| `dip_bump` | 22 | 22 | 17/22 (77%) | +0.12 | +0.12 | +0.005 | 0.43 | 0 |
| `cheap_reversal_no` | 3 | 3 | 1/3 (33%) | -0.11 | -0.11 | -0.036 | 0.11 | 2 |
| `vol_breakout` | 32 | 66 | 14/32 (44%) | -0.30 | -1.30 | -0.005 | 1.48 | 10 |
| `dip_bump_no` | 25 | 25 | 18/25 (72%) | -0.32 | -0.32 | -0.013 | 1.05 | 0 |
| `vol_breakout_inverse` | 32 | 60 | 17/32 (53%) | -0.36 | +0.64 | -0.006 | 1.70 | 9 |
| `dip_bump_turn` | 12 | 12 | 7/12 (58%) | -0.43 | -0.43 | -0.036 | 0.51 | 0 |
| `fair_value_v2` | 15 | 15 | 7/15 (47%) | -0.61 | -2.62 | -0.041 | 1.85 | 2 |
| `fair_value` | 22 | 22 | 8/22 (36%) | -0.66 | -3.66 | -0.030 | 2.07 | 6 |
| `dip_bump_turn_no` | 7 | 7 | 3/7 (43%) | -0.67 | -0.67 | -0.096 | 0.76 | 0 |
| `fair_value_v3` | 13 | 13 | 7/13 (54%) | -0.73 | -1.74 | -0.056 | 1.75 | 0 |
| `edge_trend_following` | 25 | 137 | 9/25 (36%) | -0.74 | -0.74 | -0.005 | 0.74 | 3 |
| `momentum_inverse` | 33 | 520 | 14/33 (42%) | -1.00 | -1.00 | -0.002 | 1.75 | 18 |
| `edge_momentum_inverse` | 31 | 273 | 15/31 (48%) | -1.14 | -1.14 | -0.004 | 1.72 | 12 |
| `edge_trend_following_inverse` | 26 | 148 | 13/26 (50%) | -1.52 | -1.52 | -0.010 | 1.75 | 0 |
| `trend_following_inverse` | 33 | 286 | 11/33 (33%) | -1.55 | -1.55 | -0.005 | 2.31 | 0 |
| `edge_momentum` | 27 | 161 | 5/27 (19%) | -1.88 | -1.88 | -0.012 | 1.88 | 17 |
| `trend_following` | 32 | 277 | 12/32 (38%) | -1.93 | -1.93 | -0.007 | 2.02 | 5 |
| `edge_mean_reversion_inverse` | 29 | 223 | 9/29 (31%) | -2.17 | -2.17 | -0.010 | 2.81 | 17 |
| `edge_mean_reversion` | 30 | 243 | 10/30 (33%) | -3.22 | -4.22 | -0.013 | 3.23 | 8 |
| `mean_reversion_inverse` | 30 | 282 | 8/30 (27%) | -3.40 | -3.40 | -0.012 | 3.40 | 25 |
| `momentum` | 29 | 315 | 4/29 (14%) | -3.64 | -4.64 | -0.012 | 3.74 | 26 |
| `mean_reversion` | 33 | 466 | 13/33 (39%) | -4.92 | -5.92 | -0.011 | 4.92 | 15 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
