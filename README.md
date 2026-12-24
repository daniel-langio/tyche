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

**10 runs, 298 markets observed** (2026-12-20 22:21 UTC to 2026-12-24 04:55 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (298 markets, 10 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 114 | 114 | 71/114 (62%) | +23.89 | +5.79 | +0.210 | 2.14 | 13 |
| `fair_value` | 160 | 160 | 81/160 (51%) | +15.30 | -1.83 | +0.096 | 2.96 | 31 |
| `fair_value_v3` | 68 | 68 | 51/68 (75%) | +15.09 | +4.00 | +0.222 | 1.11 | 3 |
| `late_lockin` | 36 | 36 | 34/36 (94%) | +14.89 | -0.17 | +0.414 | 0.92 | 6 |
| `cheap_reversal_no` | 53 | 53 | 26/53 (49%) | +9.44 | +1.44 | +0.178 | 0.32 | 11 |
| `fair_value_v2_no` | 107 | 107 | 56/107 (52%) | +9.39 | -1.68 | +0.088 | 3.57 | 15 |
| `late_lockin_no` | 21 | 21 | 18/21 (86%) | +9.06 | +1.03 | +0.431 | 0.00 | 8 |
| `cheap_reversal` | 66 | 66 | 20/66 (30%) | +5.79 | -4.21 | +0.088 | 1.62 | 13 |
| `fair_value_no` | 144 | 144 | 63/144 (44%) | +5.37 | -8.72 | +0.037 | 3.50 | 45 |
| `edge_mean_reversion` | 244 | 2269 | 112/244 (46%) | +4.01 | -8.99 | +0.002 | 4.07 | 18 |
| `vol_breakout_inverse` | 292 | 723 | 153/292 (52%) | +3.84 | +2.80 | +0.005 | 6.15 | 36 |
| `fair_value_v3_no` | 61 | 61 | 36/61 (59%) | +2.36 | -5.69 | +0.039 | 2.00 | 9 |
| `dip_bump_no` | 196 | 196 | 144/196 (73%) | +0.66 | +0.66 | +0.003 | 2.51 | 2 |
| `vol_breakout` | 274 | 635 | 118/274 (43%) | +0.10 | -10.98 | +0.000 | 4.88 | 78 |
| `dip_bump_turn_no` | 95 | 95 | 59/95 (62%) | -0.33 | -0.33 | -0.004 | 1.27 | 0 |
| `dip_bump_turn` | 99 | 99 | 61/99 (62%) | -0.70 | -0.70 | -0.007 | 1.35 | 0 |
| `fair_value_v4_no` | 61 | 61 | 35/61 (57%) | -1.38 | -1.38 | -0.023 | 3.62 | 9 |
| `fair_value_v4` | 68 | 68 | 39/68 (57%) | -2.30 | -2.30 | -0.034 | 3.27 | 3 |
| `dip_bump` | 206 | 206 | 146/206 (71%) | -2.32 | -2.32 | -0.011 | 3.62 | 1 |
| `edge_trend_following_inverse` | 218 | 1431 | 84/218 (39%) | -7.75 | -7.75 | -0.005 | 9.10 | 0 |
| `trend_following_inverse` | 298 | 3043 | 113/298 (38%) | -10.99 | -20.99 | -0.004 | 12.22 | 0 |
| `edge_momentum` | 218 | 1496 | 58/218 (27%) | -12.51 | -15.52 | -0.008 | 12.51 | 147 |
| `mean_reversion` | 298 | 4390 | 134/298 (45%) | -15.49 | -23.53 | -0.004 | 19.22 | 114 |
| `edge_momentum_inverse` | 259 | 2704 | 105/259 (41%) | -16.15 | -12.17 | -0.006 | 17.50 | 76 |
| `edge_trend_following` | 202 | 1295 | 44/202 (22%) | -16.45 | -17.48 | -0.013 | 16.85 | 22 |
| `edge_mean_reversion_inverse` | 233 | 1491 | 70/233 (30%) | -18.00 | -17.02 | -0.012 | 18.33 | 126 |
| `momentum` | 278 | 2863 | 94/278 (34%) | -20.99 | -24.04 | -0.007 | 21.26 | 210 |
| `momentum_inverse` | 298 | 5095 | 127/298 (43%) | -22.00 | -31.05 | -0.004 | 23.80 | 111 |
| `mean_reversion_inverse` | 263 | 2323 | 66/263 (25%) | -24.71 | -25.73 | -0.011 | 24.90 | 211 |
| `trend_following` | 294 | 2887 | 70/294 (24%) | -39.62 | -34.70 | -0.014 | 39.95 | 51 |

### Last run (33 markets, `run-20261223-2310.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 12 | 12 | 10/12 (83%) | +5.23 | +1.22 | +0.436 | 0.41 | 2 |
| `edge_mean_reversion` | 26 | 219 | 15/26 (58%) | +3.62 | +0.62 | +0.017 | 0.86 | 5 |
| `late_lockin` | 5 | 5 | 5/5 (100%) | +3.33 | +0.33 | +0.666 | 0.00 | 2 |
| `fair_value` | 19 | 19 | 10/19 (53%) | +3.25 | -0.77 | +0.171 | 1.93 | 5 |
| `fair_value_v3` | 7 | 7 | 6/7 (86%) | +2.81 | -0.19 | +0.401 | 0.50 | 1 |
| `vol_breakout_inverse` | 31 | 75 | 19/31 (61%) | +2.74 | +4.74 | +0.036 | 1.37 | 8 |
| `fair_value_v2_no` | 18 | 18 | 11/18 (61%) | +1.98 | +1.97 | +0.110 | 1.29 | 0 |
| `mean_reversion` | 33 | 437 | 16/33 (48%) | +1.94 | -0.07 | +0.004 | 1.97 | 17 |
| `fair_value_v3_no` | 12 | 12 | 9/12 (75%) | +1.48 | +1.47 | +0.123 | 0.89 | 0 |
| `cheap_reversal_no` | 4 | 4 | 2/4 (50%) | +1.09 | +0.09 | +0.272 | 0.24 | 1 |
| `fair_value_v4_no` | 12 | 12 | 9/12 (75%) | +1.06 | +1.06 | +0.089 | 0.39 | 0 |
| `edge_trend_following_inverse` | 25 | 129 | 14/25 (56%) | +1.01 | +1.01 | +0.008 | 0.42 | 0 |
| `cheap_reversal` | 6 | 6 | 2/6 (33%) | +0.95 | -0.05 | +0.158 | 0.18 | 5 |
| `fair_value_no` | 21 | 21 | 10/21 (48%) | +0.83 | +0.82 | +0.040 | 1.76 | 2 |
| `late_lockin_no` | 2 | 2 | 2/2 (100%) | +0.10 | +0.10 | +0.050 | 0.00 | 1 |
| `dip_bump` | 22 | 22 | 16/22 (73%) | +0.04 | +0.04 | +0.002 | 0.59 | 0 |
| `dip_bump_turn` | 12 | 12 | 8/12 (67%) | -0.02 | -0.02 | -0.002 | 0.67 | 0 |
| `dip_bump_no` | 19 | 19 | 13/19 (68%) | -0.06 | -0.06 | -0.003 | 0.81 | 0 |
| `trend_following_inverse` | 33 | 301 | 16/33 (48%) | -0.07 | -0.07 | -0.000 | 1.28 | 0 |
| `edge_momentum_inverse` | 28 | 237 | 14/28 (50%) | -0.16 | +1.84 | -0.001 | 2.05 | 14 |
| `momentum_inverse` | 33 | 464 | 20/33 (61%) | -0.51 | +0.49 | -0.001 | 2.68 | 17 |
| `dip_bump_turn_no` | 5 | 5 | 2/5 (40%) | -0.85 | -0.85 | -0.171 | 0.85 | 0 |
| `fair_value_v4` | 7 | 7 | 2/7 (29%) | -1.13 | -1.13 | -0.162 | 1.46 | 1 |
| `vol_breakout` | 31 | 71 | 13/31 (42%) | -1.16 | -4.17 | -0.016 | 3.72 | 9 |
| `edge_trend_following` | 22 | 117 | 4/22 (18%) | -1.70 | -2.70 | -0.015 | 2.10 | 2 |
| `edge_momentum` | 25 | 111 | 4/25 (16%) | -2.24 | -2.24 | -0.020 | 2.24 | 21 |
| `edge_mean_reversion_inverse` | 25 | 144 | 5/25 (20%) | -2.60 | -2.60 | -0.018 | 2.65 | 19 |
| `mean_reversion_inverse` | 26 | 204 | 4/26 (15%) | -2.75 | -2.75 | -0.013 | 2.75 | 28 |
| `momentum` | 30 | 217 | 7/30 (23%) | -3.06 | -3.06 | -0.014 | 3.06 | 29 |
| `trend_following` | 33 | 283 | 8/33 (24%) | -3.44 | -4.44 | -0.012 | 3.77 | 5 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
