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

**12 runs, 364 markets observed** (2026-12-20 22:21 UTC to 2026-12-25 00:35 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (364 markets, 12 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 130 | 130 | 78/130 (60%) | +23.95 | +5.85 | +0.184 | 2.14 | 21 |
| `fair_value_v3` | 82 | 82 | 59/82 (72%) | +15.58 | +4.49 | +0.190 | 1.11 | 7 |
| `fair_value` | 194 | 194 | 94/194 (48%) | +15.42 | -1.73 | +0.080 | 2.96 | 38 |
| `late_lockin` | 39 | 39 | 37/39 (95%) | +14.99 | -0.08 | +0.384 | 0.92 | 8 |
| `cheap_reversal_no` | 66 | 66 | 28/66 (42%) | +9.92 | +1.92 | +0.150 | 0.32 | 15 |
| `late_lockin_no` | 24 | 24 | 20/24 (83%) | +8.43 | +0.40 | +0.351 | 0.85 | 11 |
| `fair_value_v2_no` | 133 | 133 | 65/133 (49%) | +8.29 | -2.79 | +0.062 | 3.57 | 21 |
| `fair_value_no` | 180 | 180 | 78/180 (43%) | +6.83 | -7.27 | +0.038 | 3.50 | 55 |
| `cheap_reversal` | 78 | 78 | 21/78 (27%) | +4.71 | -5.29 | +0.060 | 1.63 | 15 |
| `edge_mean_reversion` | 296 | 2686 | 137/296 (46%) | +3.08 | -9.92 | +0.001 | 4.07 | 28 |
| `fair_value_v3_no` | 77 | 77 | 45/77 (58%) | +2.92 | -5.13 | +0.038 | 2.00 | 9 |
| `vol_breakout` | 330 | 750 | 146/330 (44%) | +0.97 | -10.12 | +0.001 | 4.88 | 95 |
| `vol_breakout_inverse` | 356 | 866 | 184/356 (52%) | +0.82 | -0.23 | +0.001 | 6.15 | 47 |
| `fair_value_v4_no` | 77 | 77 | 46/77 (60%) | -0.69 | -0.69 | -0.009 | 3.62 | 9 |
| `dip_bump` | 247 | 247 | 179/247 (72%) | -1.09 | -1.09 | -0.004 | 3.62 | 1 |
| `dip_bump_turn_no` | 115 | 115 | 70/115 (61%) | -1.26 | -1.26 | -0.011 | 2.30 | 0 |
| `dip_bump_turn` | 120 | 120 | 73/120 (61%) | -1.91 | -1.91 | -0.016 | 2.42 | 0 |
| `dip_bump_no` | 240 | 240 | 167/240 (70%) | -2.02 | -2.02 | -0.008 | 3.28 | 2 |
| `fair_value_v4` | 82 | 82 | 46/82 (56%) | -3.45 | -3.45 | -0.042 | 3.63 | 7 |
| `edge_trend_following_inverse` | 263 | 1695 | 99/263 (38%) | -11.07 | -11.07 | -0.006 | 11.37 | 0 |
| `edge_momentum` | 261 | 1749 | 73/261 (28%) | -14.43 | -17.44 | -0.008 | 14.43 | 186 |
| `trend_following_inverse` | 364 | 3674 | 131/364 (36%) | -17.24 | -27.24 | -0.005 | 17.55 | 0 |
| `edge_trend_following` | 245 | 1548 | 55/245 (22%) | -18.42 | -19.45 | -0.012 | 18.44 | 28 |
| `mean_reversion` | 363 | 5259 | 163/363 (45%) | -18.49 | -26.53 | -0.004 | 19.22 | 149 |
| `edge_momentum_inverse` | 316 | 3219 | 130/316 (41%) | -19.39 | -15.42 | -0.006 | 19.80 | 92 |
| `edge_mean_reversion_inverse` | 284 | 1798 | 88/284 (31%) | -21.32 | -20.33 | -0.012 | 21.65 | 154 |
| `momentum` | 336 | 3338 | 119/336 (35%) | -22.94 | -25.98 | -0.007 | 23.21 | 268 |
| `momentum_inverse` | 364 | 6113 | 155/364 (43%) | -28.57 | -37.62 | -0.005 | 29.73 | 142 |
| `mean_reversion_inverse` | 316 | 2690 | 78/316 (25%) | -30.25 | -31.27 | -0.011 | 30.45 | 264 |
| `trend_following` | 356 | 3525 | 86/356 (24%) | -46.06 | -41.14 | -0.013 | 46.08 | 62 |

### Last run (33 markets, `run-20261224-1853.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `vol_breakout` | 29 | 57 | 15/29 (52%) | +1.77 | +1.77 | +0.031 | 0.79 | 8 |
| `cheap_reversal_no` | 8 | 8 | 2/8 (25%) | +0.78 | +0.78 | +0.098 | 0.24 | 3 |
| `fair_value_v3` | 6 | 6 | 4/6 (67%) | +0.48 | +0.48 | +0.080 | 0.84 | 1 |
| `fair_value_v2` | 8 | 8 | 4/8 (50%) | +0.41 | +0.41 | +0.051 | 0.85 | 3 |
| `dip_bump_turn_no` | 6 | 6 | 5/6 (83%) | +0.33 | +0.33 | +0.054 | 0.06 | 0 |
| `dip_bump` | 21 | 21 | 16/21 (76%) | +0.15 | +0.15 | +0.007 | 0.60 | 0 |
| `late_lockin` | 2 | 2 | 2/2 (100%) | +0.05 | +0.04 | +0.024 | 0.00 | 1 |
| `fair_value_v4_no` | 8 | 8 | 5/8 (62%) | -0.08 | -0.08 | -0.010 | 0.52 | 0 |
| `fair_value_v4` | 6 | 6 | 3/6 (50%) | -0.11 | -0.11 | -0.018 | 0.81 | 1 |
| `mean_reversion` | 33 | 471 | 15/33 (45%) | -0.43 | -0.43 | -0.001 | 1.19 | 17 |
| `dip_bump_turn` | 11 | 11 | 7/11 (64%) | -0.49 | -0.49 | -0.044 | 0.76 | 0 |
| `cheap_reversal` | 7 | 7 | 1/7 (14%) | -0.51 | -0.51 | -0.073 | 0.89 | 1 |
| `edge_mean_reversion` | 27 | 221 | 12/27 (44%) | -0.61 | -0.61 | -0.003 | 1.93 | 5 |
| `fair_value` | 19 | 19 | 6/19 (32%) | -0.76 | -0.77 | -0.040 | 2.20 | 3 |
| `edge_trend_following` | 23 | 126 | 7/23 (30%) | -0.89 | -0.89 | -0.007 | 0.94 | 5 |
| `edge_mean_reversion_inverse` | 25 | 129 | 10/25 (40%) | -1.14 | -1.14 | -0.009 | 1.30 | 15 |
| `fair_value_v3_no` | 8 | 8 | 3/8 (38%) | -1.14 | -1.14 | -0.142 | 1.94 | 0 |
| `edge_momentum_inverse` | 29 | 263 | 15/29 (52%) | -1.23 | -1.23 | -0.005 | 1.41 | 7 |
| `fair_value_no` | 17 | 17 | 6/17 (35%) | -1.24 | -1.25 | -0.073 | 2.75 | 6 |
| `dip_bump_no` | 21 | 21 | 10/21 (48%) | -1.31 | -1.31 | -0.063 | 1.31 | 0 |
| `fair_value_v2_no` | 14 | 14 | 4/14 (29%) | -1.48 | -1.48 | -0.106 | 3.00 | 2 |
| `edge_trend_following_inverse` | 25 | 133 | 10/25 (40%) | -1.52 | -1.52 | -0.011 | 1.61 | 0 |
| `edge_momentum` | 22 | 138 | 6/22 (27%) | -2.02 | -2.02 | -0.015 | 2.02 | 21 |
| `momentum_inverse` | 33 | 535 | 15/33 (45%) | -2.11 | -2.11 | -0.004 | 3.09 | 14 |
| `trend_following_inverse` | 33 | 335 | 8/33 (24%) | -2.60 | -2.60 | -0.008 | 2.69 | 0 |
| `vol_breakout_inverse` | 32 | 72 | 13/32 (41%) | -2.72 | -2.72 | -0.038 | 2.99 | 3 |
| `momentum` | 29 | 276 | 9/29 (31%) | -3.09 | -3.09 | -0.011 | 3.10 | 29 |
| `mean_reversion_inverse` | 26 | 189 | 5/26 (19%) | -3.41 | -3.41 | -0.018 | 3.45 | 26 |
| `trend_following` | 31 | 339 | 9/31 (29%) | -3.53 | -3.54 | -0.010 | 3.55 | 6 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
