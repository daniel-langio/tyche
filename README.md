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

**21 runs, 661 markets observed** (2026-12-20 22:21 UTC to 2026-12-28 12:35 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (661 markets, 21 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 260 | 260 | 140/260 (54%) | +28.25 | +5.74 | +0.109 | 4.89 | 40 |
| `late_lockin_no` | 53 | 53 | 48/53 (91%) | +24.69 | +1.89 | +0.466 | 0.85 | 16 |
| `fair_value_v2_no` | 263 | 263 | 137/263 (52%) | +22.94 | -4.19 | +0.087 | 3.66 | 48 |
| `late_lockin` | 64 | 64 | 58/64 (91%) | +22.83 | -0.27 | +0.357 | 0.92 | 15 |
| `fair_value_no` | 343 | 343 | 158/343 (46%) | +20.35 | -8.82 | +0.059 | 4.15 | 107 |
| `fair_value` | 363 | 363 | 165/363 (45%) | +19.83 | -6.72 | +0.055 | 5.71 | 82 |
| `cheap_reversal_no` | 121 | 121 | 47/121 (39%) | +18.61 | -0.39 | +0.154 | 0.91 | 32 |
| `fair_value_v3` | 167 | 167 | 109/167 (65%) | +18.03 | +6.56 | +0.108 | 4.26 | 16 |
| `cheap_reversal` | 133 | 133 | 40/133 (30%) | +14.25 | -6.75 | +0.107 | 1.63 | 30 |
| `fair_value_v3_no` | 160 | 160 | 100/160 (62%) | +11.35 | -6.75 | +0.071 | 4.04 | 24 |
| `vol_breakout` | 587 | 1242 | 258/587 (44%) | +6.27 | -11.84 | +0.005 | 4.88 | 195 |
| `vol_breakout_inverse` | 642 | 1459 | 329/642 (51%) | -2.14 | -9.21 | -0.002 | 9.69 | 93 |
| `dip_bump_turn_no` | 195 | 195 | 109/195 (56%) | -2.88 | -2.88 | -0.015 | 3.74 | 0 |
| `fair_value_v4` | 167 | 167 | 97/167 (58%) | -3.99 | -3.99 | -0.024 | 4.94 | 15 |
| `fair_value_v4_no` | 160 | 160 | 91/160 (57%) | -4.44 | -4.44 | -0.028 | 5.43 | 23 |
| `dip_bump_turn` | 212 | 212 | 125/212 (59%) | -4.89 | -4.89 | -0.023 | 5.25 | 0 |
| `dip_bump` | 446 | 446 | 314/446 (70%) | -5.58 | -5.58 | -0.013 | 6.32 | 5 |
| `dip_bump_no` | 439 | 439 | 304/439 (69%) | -6.96 | -6.96 | -0.016 | 8.22 | 4 |
| `edge_mean_reversion` | 552 | 4859 | 240/552 (43%) | -10.12 | -33.12 | -0.002 | 15.19 | 56 |
| `edge_trend_following_inverse` | 486 | 2906 | 185/486 (38%) | -20.03 | -20.03 | -0.007 | 20.33 | 0 |
| `edge_momentum` | 486 | 3161 | 143/486 (29%) | -24.29 | -29.30 | -0.008 | 24.29 | 339 |
| `edge_trend_following` | 464 | 2775 | 122/464 (26%) | -30.05 | -31.09 | -0.011 | 30.25 | 45 |
| `trend_following_inverse` | 659 | 6467 | 229/659 (35%) | -30.84 | -50.83 | -0.005 | 31.91 | 0 |
| `edge_mean_reversion_inverse` | 523 | 3367 | 163/523 (31%) | -34.39 | -34.40 | -0.010 | 35.07 | 294 |
| `edge_momentum_inverse` | 579 | 5638 | 244/579 (42%) | -36.74 | -34.76 | -0.006 | 37.56 | 180 |
| `momentum` | 604 | 5882 | 205/604 (34%) | -43.30 | -47.34 | -0.007 | 43.76 | 498 |
| `mean_reversion_inverse` | 586 | 4915 | 161/586 (27%) | -44.62 | -50.38 | -0.009 | 44.81 | 511 |
| `momentum_inverse` | 661 | 10814 | 282/661 (43%) | -49.23 | -75.27 | -0.005 | 49.61 | 282 |
| `mean_reversion` | 656 | 9347 | 276/656 (42%) | -52.10 | -66.15 | -0.006 | 52.10 | 298 |
| `trend_following` | 650 | 6314 | 159/650 (24%) | -78.30 | -66.41 | -0.012 | 78.30 | 106 |

### Last run (33 markets, `run-20261228-0652.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v3_no` | 6 | 6 | 6/6 (100%) | +2.38 | +0.38 | +0.397 | 0.00 | 1 |
| `fair_value_v2_no` | 11 | 11 | 7/11 (64%) | +2.12 | -0.88 | +0.193 | 0.42 | 2 |
| `fair_value_no` | 19 | 19 | 11/19 (58%) | +2.02 | +0.01 | +0.106 | 0.89 | 3 |
| `fair_value_v2` | 14 | 14 | 7/14 (50%) | +1.74 | +1.73 | +0.124 | 1.03 | 1 |
| `cheap_reversal_no` | 7 | 7 | 3/7 (43%) | +1.69 | -0.31 | +0.242 | 0.32 | 0 |
| `vol_breakout` | 27 | 54 | 12/27 (44%) | +1.18 | +0.17 | +0.022 | 0.50 | 11 |
| `late_lockin_no` | 1 | 1 | 1/1 (100%) | +1.00 | -0.00 | +0.999 | 0.00 | 2 |
| `cheap_reversal` | 8 | 8 | 3/8 (38%) | +0.89 | -0.11 | +0.111 | 0.57 | 0 |
| `fair_value_v4` | 6 | 6 | 5/6 (83%) | +0.47 | +0.47 | +0.078 | 0.50 | 1 |
| `fair_value_v4_no` | 6 | 6 | 5/6 (83%) | +0.45 | +0.45 | +0.075 | 0.46 | 1 |
| `vol_breakout_inverse` | 30 | 65 | 18/30 (60%) | +0.24 | -0.76 | +0.004 | 1.05 | 7 |
| `edge_mean_reversion_inverse` | 22 | 149 | 9/22 (41%) | +0.24 | -0.76 | +0.002 | 0.74 | 18 |
| `late_lockin` | 6 | 6 | 3/6 (50%) | -0.02 | -0.02 | -0.003 | 0.24 | 1 |
| `dip_bump_turn_no` | 8 | 8 | 2/8 (25%) | -0.19 | -0.19 | -0.024 | 0.27 | 0 |
| `fair_value_v3` | 6 | 6 | 3/6 (50%) | -0.28 | +0.72 | -0.047 | 1.55 | 1 |
| `dip_bump_turn` | 13 | 13 | 7/13 (54%) | -0.37 | -0.37 | -0.029 | 0.48 | 0 |
| `edge_momentum_inverse` | 29 | 282 | 15/29 (52%) | -0.60 | -1.60 | -0.002 | 1.29 | 12 |
| `mean_reversion_inverse` | 25 | 224 | 9/25 (36%) | -0.75 | -1.75 | -0.003 | 0.89 | 24 |
| `fair_value` | 16 | 16 | 4/16 (25%) | -0.83 | -0.83 | -0.052 | 2.30 | 6 |
| `edge_trend_following_inverse` | 22 | 149 | 10/22 (45%) | -1.15 | -1.15 | -0.008 | 1.49 | 0 |
| `dip_bump` | 23 | 23 | 14/23 (61%) | -1.18 | -1.18 | -0.051 | 1.23 | 0 |
| `edge_trend_following` | 23 | 176 | 6/23 (26%) | -1.28 | -1.28 | -0.007 | 1.48 | 1 |
| `dip_bump_no` | 18 | 18 | 8/18 (44%) | -1.34 | -1.34 | -0.075 | 1.34 | 0 |
| `edge_momentum` | 24 | 167 | 6/24 (25%) | -1.40 | -1.40 | -0.008 | 1.40 | 12 |
| `momentum_inverse` | 33 | 499 | 16/33 (48%) | -1.72 | -3.72 | -0.003 | 1.96 | 19 |
| `trend_following_inverse` | 32 | 284 | 10/32 (31%) | -1.81 | -2.81 | -0.006 | 2.61 | 0 |
| `momentum` | 30 | 353 | 10/30 (33%) | -1.95 | -1.95 | -0.005 | 2.14 | 21 |
| `edge_mean_reversion` | 28 | 250 | 12/28 (43%) | -2.64 | -2.64 | -0.011 | 2.83 | 1 |
| `trend_following` | 33 | 318 | 4/33 (12%) | -3.65 | -2.66 | -0.011 | 3.65 | 2 |
| `mean_reversion` | 32 | 378 | 13/32 (41%) | -5.99 | -4.99 | -0.016 | 6.05 | 15 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
