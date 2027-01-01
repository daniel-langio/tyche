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

**29 runs, 925 markets observed** (2026-12-20 22:21 UTC to 2027-01-01 01:40 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (300 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (925 markets, 29 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 358 | 358 | 188/358 (53%) | +35.47 | -1.08 | +0.099 | 4.89 | 57 |
| `late_lockin` | 82 | 82 | 75/82 (91%) | +32.16 | +0.05 | +0.392 | 0.92 | 24 |
| `late_lockin_no` | 72 | 72 | 61/72 (85%) | +30.87 | +1.05 | +0.429 | 0.95 | 24 |
| `fair_value_v2_no` | 378 | 378 | 190/378 (50%) | +30.61 | -8.31 | +0.081 | 3.66 | 62 |
| `fair_value` | 501 | 501 | 228/501 (46%) | +29.84 | -10.78 | +0.060 | 6.77 | 115 |
| `fair_value_no` | 489 | 489 | 221/489 (45%) | +29.45 | -9.54 | +0.060 | 4.15 | 136 |
| `cheap_reversal_no` | 187 | 187 | 70/187 (37%) | +25.77 | -1.22 | +0.138 | 0.92 | 42 |
| `cheap_reversal` | 189 | 189 | 61/189 (32%) | +24.88 | -7.12 | +0.132 | 1.63 | 41 |
| `fair_value_v3` | 229 | 229 | 148/229 (65%) | +22.56 | +1.05 | +0.099 | 4.26 | 28 |
| `fair_value_v3_no` | 229 | 229 | 146/229 (64%) | +20.59 | -5.29 | +0.090 | 4.04 | 29 |
| `vol_breakout` | 813 | 1716 | 363/813 (45%) | +11.79 | -15.35 | +0.007 | 4.88 | 280 |
| `vol_breakout_inverse` | 900 | 2025 | 464/900 (52%) | +0.84 | -15.28 | +0.000 | 11.73 | 132 |
| `early_stable` | 1 | 1 | 1/1 (100%) | +0.08 | +0.08 | +0.080 | 0.00 | 0 |
| `early_stable_inverse` | 1 | 1 | 0/1 (0%) | -0.10 | -0.10 | -0.100 | 0.10 | 0 |
| `fair_value_v4_no` | 229 | 229 | 135/229 (59%) | -3.81 | -3.81 | -0.017 | 5.88 | 28 |
| `dip_bump_turn_no` | 274 | 274 | 149/274 (54%) | -4.90 | -4.90 | -0.018 | 5.57 | 2 |
| `dip_bump_turn` | 274 | 274 | 163/274 (59%) | -6.13 | -6.13 | -0.022 | 6.46 | 1 |
| `fair_value_v4` | 229 | 229 | 134/229 (59%) | -7.08 | -7.08 | -0.031 | 7.31 | 26 |
| `dip_bump` | 617 | 617 | 429/617 (70%) | -7.53 | -7.53 | -0.012 | 9.51 | 6 |
| `dip_bump_no` | 627 | 627 | 426/627 (68%) | -12.89 | -12.89 | -0.021 | 14.81 | 7 |
| `edge_mean_reversion` | 767 | 6660 | 333/767 (43%) | -14.45 | -52.45 | -0.002 | 21.30 | 76 |
| `edge_momentum` | 671 | 4284 | 206/671 (31%) | -24.68 | -32.69 | -0.006 | 26.76 | 465 |
| `edge_trend_following_inverse` | 666 | 3968 | 245/666 (37%) | -29.58 | -29.58 | -0.007 | 29.92 | 0 |
| `edge_trend_following` | 635 | 3797 | 169/635 (27%) | -39.77 | -40.81 | -0.011 | 39.77 | 66 |
| `edge_mean_reversion_inverse` | 721 | 4524 | 227/721 (31%) | -41.93 | -41.96 | -0.009 | 42.46 | 427 |
| `trend_following_inverse` | 919 | 8929 | 315/919 (34%) | -43.90 | -72.89 | -0.005 | 44.43 | 0 |
| `momentum` | 841 | 7930 | 287/841 (34%) | -54.39 | -61.44 | -0.007 | 55.05 | 710 |
| `mean_reversion_inverse` | 821 | 6718 | 234/821 (29%) | -54.49 | -63.25 | -0.008 | 54.72 | 724 |
| `edge_momentum_inverse` | 799 | 7677 | 332/799 (42%) | -58.69 | -56.72 | -0.008 | 59.30 | 250 |
| `momentum_inverse` | 925 | 14949 | 397/925 (43%) | -71.72 | -110.48 | -0.005 | 72.16 | 403 |
| `mean_reversion` | 916 | 12856 | 391/916 (43%) | -72.49 | -100.54 | -0.006 | 73.76 | 430 |
| `trend_following` | 908 | 8827 | 224/908 (25%) | -109.73 | -91.88 | -0.012 | 109.73 | 146 |

### Last run (33 markets, `run-20261231-1957.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `vol_breakout` | 27 | 53 | 17/27 (63%) | +4.21 | +1.21 | +0.080 | 0.90 | 10 |
| `cheap_reversal` | 8 | 8 | 4/8 (50%) | +3.41 | +0.41 | +0.427 | 0.05 | 3 |
| `late_lockin` | 3 | 3 | 3/3 (100%) | +2.06 | +0.06 | +0.686 | 0.00 | 1 |
| `edge_momentum` | 23 | 114 | 9/23 (39%) | +1.86 | -0.14 | +0.016 | 0.60 | 17 |
| `fair_value` | 16 | 16 | 8/16 (50%) | +1.55 | -1.46 | +0.097 | 1.02 | 5 |
| `fair_value_v3` | 10 | 10 | 7/10 (70%) | +1.39 | -0.61 | +0.139 | 0.63 | 1 |
| `edge_mean_reversion` | 26 | 227 | 15/26 (58%) | +1.35 | -2.65 | +0.006 | 0.80 | 4 |
| `fair_value_v2` | 13 | 13 | 7/13 (54%) | +1.06 | -1.94 | +0.082 | 1.05 | 4 |
| `fair_value_v3_no` | 6 | 6 | 4/6 (67%) | +1.05 | -0.95 | +0.175 | 1.21 | 3 |
| `cheap_reversal_no` | 5 | 5 | 2/5 (40%) | +0.95 | -0.04 | +0.191 | 0.17 | 2 |
| `dip_bump` | 24 | 24 | 19/24 (79%) | +0.89 | +0.89 | +0.037 | 0.40 | 0 |
| `late_lockin_no` | 3 | 3 | 1/3 (33%) | +0.05 | +0.05 | +0.016 | 0.95 | 0 |
| `dip_bump_no` | 19 | 19 | 14/19 (74%) | +0.05 | +0.05 | +0.002 | 0.67 | 0 |
| `fair_value_v4_no` | 6 | 6 | 4/6 (67%) | -0.02 | -0.02 | -0.003 | 0.94 | 3 |
| `fair_value_v2_no` | 15 | 15 | 5/15 (33%) | -0.05 | -1.05 | -0.003 | 1.67 | 1 |
| `dip_bump_turn` | 6 | 6 | 4/6 (67%) | -0.13 | -0.13 | -0.022 | 0.30 | 0 |
| `momentum` | 31 | 227 | 11/31 (35%) | -0.31 | -2.31 | -0.001 | 1.56 | 26 |
| `mean_reversion` | 33 | 465 | 13/33 (39%) | -0.41 | -4.41 | -0.001 | 1.67 | 19 |
| `vol_breakout_inverse` | 32 | 63 | 17/32 (53%) | -0.47 | -2.47 | -0.007 | 2.34 | 7 |
| `dip_bump_turn_no` | 6 | 6 | 1/6 (17%) | -0.48 | -0.48 | -0.080 | 0.54 | 0 |
| `edge_trend_following` | 20 | 124 | 5/20 (25%) | -0.99 | -0.99 | -0.008 | 1.30 | 3 |
| `fair_value_no` | 19 | 19 | 6/19 (32%) | -1.03 | -1.04 | -0.054 | 1.88 | 4 |
| `mean_reversion_inverse` | 30 | 162 | 9/30 (30%) | -1.13 | -1.13 | -0.007 | 1.17 | 30 |
| `fair_value_v4` | 10 | 10 | 4/10 (40%) | -1.54 | -1.54 | -0.154 | 1.96 | 1 |
| `edge_mean_reversion_inverse` | 27 | 153 | 7/27 (26%) | -1.70 | -1.70 | -0.011 | 1.89 | 19 |
| `edge_trend_following_inverse` | 21 | 131 | 5/21 (24%) | -1.96 | -1.96 | -0.015 | 2.00 | 0 |
| `trend_following_inverse` | 33 | 309 | 11/33 (33%) | -2.27 | -3.27 | -0.007 | 2.50 | 0 |
| `trend_following` | 33 | 319 | 10/33 (30%) | -2.78 | -2.78 | -0.009 | 2.93 | 7 |
| `edge_momentum_inverse` | 26 | 267 | 10/26 (38%) | -3.23 | -3.23 | -0.012 | 3.61 | 11 |
| `momentum_inverse` | 33 | 521 | 14/33 (42%) | -3.57 | -5.57 | -0.007 | 3.83 | 14 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
