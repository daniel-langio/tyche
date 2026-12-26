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

**14 runs, 430 markets observed** (2026-12-20 22:21 UTC to 2026-12-26 00:30 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (430 markets, 14 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 152 | 152 | 89/152 (59%) | +24.34 | +5.22 | +0.160 | 2.14 | 25 |
| `fair_value` | 223 | 223 | 108/223 (48%) | +18.11 | -1.06 | +0.081 | 2.96 | 48 |
| `late_lockin` | 43 | 43 | 41/43 (95%) | +16.92 | -0.15 | +0.394 | 0.92 | 10 |
| `fair_value_v3` | 99 | 99 | 69/99 (70%) | +15.88 | +3.78 | +0.160 | 1.37 | 10 |
| `fair_value_v2_no` | 165 | 165 | 83/165 (50%) | +12.74 | -3.35 | +0.077 | 3.57 | 25 |
| `late_lockin_no` | 30 | 30 | 26/30 (87%) | +12.66 | +0.63 | +0.422 | 0.85 | 14 |
| `cheap_reversal_no` | 81 | 81 | 32/81 (40%) | +11.76 | +0.76 | +0.145 | 0.83 | 20 |
| `fair_value_no` | 217 | 217 | 97/217 (45%) | +11.43 | -6.69 | +0.053 | 3.50 | 65 |
| `cheap_reversal` | 85 | 85 | 24/85 (28%) | +6.85 | -5.15 | +0.081 | 1.63 | 20 |
| `fair_value_v3_no` | 93 | 93 | 57/93 (61%) | +6.17 | -4.89 | +0.066 | 2.00 | 11 |
| `vol_breakout` | 389 | 860 | 175/389 (45%) | +1.96 | -11.14 | +0.002 | 4.88 | 120 |
| `edge_mean_reversion` | 351 | 3073 | 162/351 (46%) | +1.60 | -13.40 | +0.001 | 4.45 | 32 |
| `vol_breakout_inverse` | 421 | 1005 | 216/421 (51%) | +0.83 | -1.23 | +0.001 | 6.15 | 55 |
| `fair_value_v4_no` | 93 | 93 | 55/93 (59%) | -1.87 | -1.87 | -0.020 | 3.62 | 11 |
| `dip_bump_turn_no` | 137 | 137 | 80/137 (58%) | -2.22 | -2.22 | -0.016 | 2.78 | 0 |
| `dip_bump` | 288 | 288 | 204/288 (71%) | -2.96 | -2.96 | -0.010 | 3.70 | 2 |
| `dip_bump_turn` | 133 | 133 | 79/133 (59%) | -3.21 | -3.21 | -0.024 | 3.60 | 0 |
| `dip_bump_no` | 290 | 290 | 200/290 (69%) | -3.72 | -3.72 | -0.013 | 5.37 | 2 |
| `fair_value_v4` | 99 | 99 | 56/99 (57%) | -4.53 | -4.53 | -0.046 | 4.94 | 9 |
| `edge_momentum` | 306 | 1958 | 98/306 (32%) | -13.24 | -16.25 | -0.007 | 15.07 | 226 |
| `edge_trend_following_inverse` | 309 | 1930 | 111/309 (36%) | -15.02 | -15.02 | -0.008 | 15.32 | 0 |
| `edge_trend_following` | 286 | 1775 | 73/286 (26%) | -18.61 | -19.65 | -0.011 | 18.88 | 34 |
| `edge_momentum_inverse` | 371 | 3713 | 153/371 (41%) | -23.05 | -19.07 | -0.006 | 23.28 | 109 |
| `trend_following_inverse` | 430 | 4270 | 145/430 (34%) | -23.29 | -36.29 | -0.005 | 23.60 | 0 |
| `edge_mean_reversion_inverse` | 336 | 2047 | 99/336 (29%) | -24.37 | -23.39 | -0.012 | 24.89 | 183 |
| `mean_reversion` | 429 | 6145 | 188/429 (44%) | -24.49 | -34.53 | -0.004 | 24.56 | 182 |
| `momentum` | 395 | 3822 | 149/395 (38%) | -24.84 | -26.88 | -0.006 | 26.10 | 324 |
| `mean_reversion_inverse` | 379 | 3104 | 94/379 (25%) | -33.44 | -35.46 | -0.011 | 33.64 | 321 |
| `momentum_inverse` | 430 | 7191 | 182/430 (42%) | -33.46 | -46.51 | -0.005 | 34.53 | 169 |
| `trend_following` | 421 | 4106 | 111/421 (26%) | -49.85 | -42.94 | -0.012 | 49.85 | 73 |

### Last run (33 markets, `run-20261225-1847.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value` | 20 | 20 | 11/20 (55%) | +2.63 | +1.62 | +0.131 | 1.16 | 2 |
| `fair_value_no` | 21 | 21 | 11/21 (52%) | +2.03 | +1.02 | +0.097 | 1.21 | 4 |
| `fair_value_v2_no` | 17 | 17 | 10/17 (59%) | +2.00 | +0.99 | +0.118 | 1.56 | 3 |
| `vol_breakout` | 30 | 47 | 16/30 (53%) | +1.82 | +0.82 | +0.039 | 0.92 | 10 |
| `cheap_reversal` | 2 | 2 | 2/2 (100%) | +1.59 | +0.59 | +0.794 | 0.00 | 3 |
| `edge_momentum` | 25 | 125 | 14/25 (56%) | +1.39 | +1.39 | +0.011 | 0.43 | 17 |
| `fair_value_v2` | 13 | 13 | 8/13 (62%) | +1.34 | +1.33 | +0.103 | 0.99 | 2 |
| `late_lockin_no` | 2 | 2 | 2/2 (100%) | +1.06 | +0.06 | +0.530 | 0.00 | 1 |
| `fair_value_v3_no` | 9 | 9 | 6/9 (67%) | +1.06 | +0.06 | +0.118 | 1.26 | 2 |
| `late_lockin` | 3 | 3 | 3/3 (100%) | +0.93 | -0.07 | +0.310 | 0.00 | 2 |
| `fair_value_v3` | 10 | 10 | 7/10 (70%) | +0.85 | +0.84 | +0.085 | 0.99 | 2 |
| `cheap_reversal_no` | 6 | 6 | 1/6 (17%) | +0.62 | -0.38 | +0.104 | 0.21 | 0 |
| `fair_value_v4` | 10 | 10 | 8/10 (80%) | +0.41 | +0.41 | +0.041 | 1.06 | 1 |
| `edge_mean_reversion` | 30 | 203 | 17/30 (57%) | +0.32 | -1.68 | +0.002 | 0.91 | 2 |
| `edge_trend_following` | 23 | 97 | 11/23 (48%) | +0.23 | +0.23 | +0.002 | 0.38 | 2 |
| `fair_value_v4_no` | 9 | 9 | 6/9 (67%) | -0.41 | -0.41 | -0.046 | 1.32 | 2 |
| `dip_bump_no` | 25 | 25 | 17/25 (68%) | -0.48 | -0.48 | -0.019 | 0.88 | 0 |
| `momentum` | 32 | 290 | 17/32 (53%) | -0.62 | -0.62 | -0.002 | 1.65 | 25 |
| `dip_bump_turn_no` | 12 | 12 | 6/12 (50%) | -0.66 | -0.66 | -0.055 | 0.69 | 0 |
| `dip_bump_turn` | 7 | 7 | 3/7 (43%) | -0.79 | -0.79 | -0.113 | 0.89 | 0 |
| `trend_following` | 33 | 288 | 13/33 (39%) | -0.97 | +0.03 | -0.003 | 1.35 | 2 |
| `dip_bump` | 23 | 23 | 12/23 (52%) | -1.85 | -1.85 | -0.081 | 2.02 | 0 |
| `edge_trend_following_inverse` | 25 | 109 | 10/25 (40%) | -1.91 | -1.91 | -0.018 | 1.91 | 0 |
| `edge_mean_reversion_inverse` | 29 | 136 | 4/29 (14%) | -2.06 | -2.06 | -0.015 | 2.54 | 14 |
| `mean_reversion_inverse` | 31 | 204 | 7/31 (23%) | -2.30 | -2.30 | -0.011 | 2.32 | 28 |
| `vol_breakout_inverse` | 32 | 62 | 13/32 (41%) | -2.46 | -1.46 | -0.040 | 3.63 | 3 |
| `edge_momentum_inverse` | 29 | 224 | 11/29 (38%) | -2.76 | -2.76 | -0.012 | 2.79 | 4 |
| `mean_reversion` | 33 | 454 | 13/33 (39%) | -3.58 | -5.58 | -0.008 | 3.65 | 16 |
| `trend_following_inverse` | 33 | 283 | 8/33 (24%) | -4.27 | -5.27 | -0.015 | 4.27 | 0 |
| `momentum_inverse` | 33 | 493 | 11/33 (33%) | -4.50 | -4.50 | -0.009 | 5.38 | 14 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
