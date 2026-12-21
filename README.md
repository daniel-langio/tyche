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

**3 runs, 67 markets observed** (2026-12-20 22:21 UTC to 2026-12-21 15:20 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (300 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (67 markets, 3 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 29 | 29 | 16/29 (55%) | +3.96 | -1.08 | +0.137 | 1.10 | 0 |
| `late_lockin` | 8 | 8 | 7/8 (88%) | +3.88 | -0.15 | +0.485 | 0.01 | 0 |
| `fair_value_v3` | 18 | 18 | 13/18 (72%) | +3.84 | +0.80 | +0.213 | 1.10 | 0 |
| `fair_value` | 45 | 45 | 21/45 (47%) | +2.75 | -1.29 | +0.061 | 2.26 | 0 |
| `cheap_reversal` | 22 | 22 | 7/22 (32%) | +1.89 | -1.11 | +0.086 | 0.71 | 0 |
| `cheap_reversal_no` | 13 | 13 | 5/13 (38%) | +0.61 | +0.61 | +0.047 | 0.31 | 0 |
| `dip_bump_turn_no` | 26 | 26 | 16/26 (62%) | +0.39 | +0.39 | +0.015 | 0.44 | 0 |
| `late_lockin_no` | 1 | 1 | 0/1 (0%) | +0.00 | -0.00 | +0.000 | 0.00 | 0 |
| `vol_breakout_inverse` | 66 | 181 | 35/66 (53%) | -0.06 | +2.90 | -0.000 | 2.68 | 0 |
| `fair_value_v3_no` | 13 | 13 | 7/13 (54%) | -0.15 | -0.17 | -0.011 | 1.39 | 0 |
| `dip_bump_turn` | 24 | 24 | 15/24 (62%) | -0.17 | -0.17 | -0.007 | 0.49 | 0 |
| `fair_value_v2_no` | 22 | 22 | 10/22 (45%) | -0.19 | -0.21 | -0.009 | 1.66 | 0 |
| `dip_bump` | 50 | 50 | 37/50 (74%) | -0.19 | -0.19 | -0.004 | 1.20 | 0 |
| `fair_value_v4_no` | 13 | 13 | 6/13 (46%) | -0.71 | -0.71 | -0.055 | 0.99 | 0 |
| `fair_value_no` | 38 | 38 | 16/38 (42%) | -1.41 | -2.44 | -0.037 | 3.50 | 0 |
| `fair_value_v4` | 18 | 18 | 9/18 (50%) | -1.47 | -1.47 | -0.082 | 2.01 | 0 |
| `dip_bump_no` | 47 | 47 | 28/47 (60%) | -1.93 | -1.93 | -0.041 | 2.47 | 0 |
| `edge_trend_following_inverse` | 48 | 324 | 15/48 (31%) | -2.32 | -2.32 | -0.007 | 2.62 | 0 |
| `vol_breakout` | 66 | 181 | 26/66 (39%) | -2.59 | -5.64 | -0.014 | 4.09 | 0 |
| `trend_following_inverse` | 67 | 676 | 22/67 (33%) | -3.38 | -5.38 | -0.005 | 3.76 | 0 |
| `edge_mean_reversion` | 59 | 626 | 19/59 (32%) | -3.61 | -4.61 | -0.006 | 3.61 | 0 |
| `edge_trend_following` | 48 | 324 | 12/48 (25%) | -4.03 | -4.06 | -0.013 | 4.05 | 0 |
| `edge_momentum` | 63 | 733 | 19/63 (30%) | -5.07 | -8.08 | -0.007 | 5.29 | 0 |
| `edge_mean_reversion_inverse` | 59 | 626 | 21/59 (36%) | -6.81 | -5.82 | -0.011 | 7.14 | 0 |
| `edge_momentum_inverse` | 63 | 733 | 16/63 (25%) | -7.07 | -4.10 | -0.010 | 7.30 | 0 |
| `momentum` | 67 | 1392 | 28/67 (42%) | -8.38 | -11.42 | -0.006 | 9.20 | 0 |
| `mean_reversion` | 67 | 1227 | 25/67 (37%) | -8.60 | -7.62 | -0.007 | 8.60 | 0 |
| `trend_following` | 67 | 676 | 19/67 (28%) | -9.64 | -7.68 | -0.014 | 9.70 | 0 |
| `mean_reversion_inverse` | 67 | 1227 | 24/67 (36%) | -10.39 | -11.41 | -0.009 | 10.59 | 0 |
| `momentum_inverse` | 67 | 1392 | 18/67 (27%) | -13.28 | -10.32 | -0.009 | 13.46 | 0 |

### Last run (33 markets, `run-20261221-0935.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v3` | 10 | 10 | 8/10 (80%) | +2.82 | +1.79 | +0.282 | 0.38 | 0 |
| `fair_value_v2` | 15 | 15 | 9/15 (60%) | +2.25 | +0.23 | +0.150 | 0.48 | 0 |
| `fair_value` | 23 | 23 | 10/23 (43%) | +1.23 | -0.80 | +0.053 | 1.10 | 0 |
| `late_lockin` | 4 | 4 | 3/4 (75%) | +1.13 | +0.11 | +0.282 | 0.01 | 0 |
| `cheap_reversal_no` | 8 | 8 | 3/8 (38%) | +0.67 | +0.67 | +0.083 | 0.20 | 0 |
| `fair_value_no` | 17 | 17 | 9/17 (53%) | +0.62 | +1.59 | +0.036 | 1.30 | 0 |
| `cheap_reversal` | 11 | 11 | 2/11 (18%) | +0.32 | -0.68 | +0.029 | 0.52 | 0 |
| `fair_value_v3_no` | 5 | 5 | 3/5 (60%) | +0.07 | +1.06 | +0.014 | 0.78 | 0 |
| `dip_bump_turn_no` | 13 | 13 | 7/13 (54%) | +0.04 | +0.04 | +0.003 | 0.44 | 0 |
| `late_lockin_no` | 1 | 1 | 0/1 (0%) | +0.00 | -0.00 | +0.000 | 0.00 | 0 |
| `fair_value_v2_no` | 11 | 11 | 5/11 (45%) | -0.04 | +0.94 | -0.004 | 1.37 | 0 |
| `dip_bump_turn` | 12 | 12 | 8/12 (67%) | -0.14 | -0.14 | -0.011 | 0.49 | 0 |
| `fair_value_v4_no` | 5 | 5 | 2/5 (40%) | -0.27 | -0.27 | -0.054 | 0.49 | 0 |
| `fair_value_v4` | 10 | 10 | 6/10 (60%) | -0.35 | -0.35 | -0.035 | 0.89 | 0 |
| `dip_bump` | 24 | 24 | 17/24 (71%) | -0.38 | -0.38 | -0.016 | 1.02 | 0 |
| `vol_breakout_inverse` | 32 | 90 | 16/32 (50%) | -0.50 | +0.48 | -0.006 | 2.52 | 0 |
| `vol_breakout` | 32 | 90 | 13/32 (41%) | -0.77 | -1.79 | -0.009 | 1.99 | 0 |
| `dip_bump_no` | 25 | 25 | 13/25 (52%) | -1.46 | -1.46 | -0.058 | 1.89 | 0 |
| `edge_trend_following_inverse` | 25 | 207 | 7/25 (28%) | -1.70 | -1.70 | -0.008 | 2.23 | 0 |
| `edge_trend_following` | 25 | 207 | 6/25 (24%) | -2.38 | -2.39 | -0.011 | 2.40 | 0 |
| `edge_mean_reversion` | 29 | 334 | 8/29 (28%) | -2.73 | -2.73 | -0.008 | 3.23 | 0 |
| `edge_mean_reversion_inverse` | 29 | 334 | 9/29 (31%) | -2.77 | -2.77 | -0.008 | 2.77 | 0 |
| `trend_following_inverse` | 33 | 352 | 9/33 (27%) | -3.13 | -3.13 | -0.009 | 3.21 | 0 |
| `edge_momentum` | 31 | 403 | 9/31 (29%) | -3.19 | -4.19 | -0.008 | 3.50 | 0 |
| `edge_momentum_inverse` | 31 | 403 | 8/31 (26%) | -3.38 | -2.41 | -0.008 | 3.38 | 0 |
| `mean_reversion` | 33 | 613 | 14/33 (42%) | -3.48 | -3.49 | -0.006 | 3.48 | 0 |
| `trend_following` | 33 | 352 | 10/33 (30%) | -3.68 | -3.70 | -0.010 | 3.74 | 0 |
| `momentum` | 33 | 711 | 15/33 (45%) | -4.59 | -5.61 | -0.006 | 5.46 | 0 |
| `mean_reversion_inverse` | 33 | 613 | 12/33 (36%) | -5.77 | -5.77 | -0.009 | 6.14 | 0 |
| `momentum_inverse` | 33 | 711 | 8/33 (24%) | -6.14 | -5.17 | -0.009 | 6.14 | 0 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
