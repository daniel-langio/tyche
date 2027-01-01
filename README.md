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

**30 runs, 958 markets observed** (2026-12-20 22:21 UTC to 2027-01-01 12:50 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (300 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (958 markets, 30 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 376 | 376 | 194/376 (52%) | +34.10 | -1.46 | +0.091 | 4.89 | 57 |
| `late_lockin` | 86 | 86 | 77/86 (90%) | +32.27 | +0.15 | +0.375 | 0.92 | 25 |
| `late_lockin_no` | 73 | 73 | 62/73 (85%) | +31.84 | +1.03 | +0.436 | 0.95 | 25 |
| `fair_value_v2_no` | 394 | 394 | 198/394 (50%) | +31.79 | -8.14 | +0.081 | 3.66 | 63 |
| `fair_value_no` | 505 | 505 | 228/505 (45%) | +29.76 | -9.24 | +0.059 | 4.15 | 140 |
| `fair_value` | 521 | 521 | 235/521 (45%) | +28.31 | -11.32 | +0.054 | 6.77 | 119 |
| `cheap_reversal_no` | 194 | 194 | 72/194 (37%) | +27.01 | -1.99 | +0.139 | 0.92 | 45 |
| `cheap_reversal` | 197 | 197 | 64/197 (32%) | +26.24 | -7.76 | +0.133 | 1.63 | 44 |
| `fair_value_v3` | 240 | 240 | 154/240 (64%) | +22.97 | +1.46 | +0.096 | 4.26 | 29 |
| `fair_value_v3_no` | 239 | 239 | 153/239 (64%) | +22.31 | -4.58 | +0.093 | 4.04 | 29 |
| `vol_breakout` | 838 | 1758 | 371/838 (44%) | +12.31 | -15.83 | +0.007 | 4.88 | 296 |
| `vol_breakout_inverse` | 932 | 2090 | 483/932 (52%) | +3.68 | -14.44 | +0.002 | 11.73 | 136 |
| `early_stable` | 2 | 2 | 2/2 (100%) | +0.24 | +0.24 | +0.120 | 0.00 | 0 |
| `early_stable_inverse` | 2 | 2 | 0/2 (0%) | -0.28 | -0.28 | -0.140 | 0.28 | 0 |
| `fair_value_v4_no` | 239 | 239 | 140/239 (59%) | -4.03 | -4.03 | -0.017 | 5.88 | 28 |
| `dip_bump_turn_no` | 287 | 287 | 158/287 (55%) | -4.86 | -4.86 | -0.017 | 5.89 | 2 |
| `dip_bump_turn` | 284 | 284 | 171/284 (60%) | -5.88 | -5.88 | -0.021 | 6.46 | 1 |
| `fair_value_v4` | 240 | 240 | 142/240 (59%) | -6.59 | -6.59 | -0.028 | 7.31 | 27 |
| `dip_bump` | 634 | 634 | 440/634 (69%) | -7.69 | -7.69 | -0.012 | 9.51 | 6 |
| `dip_bump_no` | 648 | 648 | 439/648 (68%) | -13.39 | -13.39 | -0.021 | 14.81 | 7 |
| `edge_mean_reversion` | 794 | 7119 | 345/794 (43%) | -17.71 | -56.71 | -0.003 | 22.59 | 80 |
| `edge_momentum` | 699 | 4456 | 215/699 (31%) | -26.13 | -34.14 | -0.006 | 26.76 | 486 |
| `edge_trend_following_inverse` | 692 | 4088 | 252/692 (36%) | -30.20 | -31.20 | -0.007 | 30.51 | 0 |
| `edge_trend_following` | 660 | 3932 | 179/660 (27%) | -41.59 | -41.63 | -0.011 | 41.63 | 66 |
| `edge_mean_reversion_inverse` | 748 | 4844 | 235/748 (31%) | -44.27 | -44.29 | -0.009 | 44.71 | 445 |
| `trend_following_inverse` | 951 | 9167 | 326/951 (34%) | -44.50 | -75.49 | -0.005 | 44.81 | 0 |
| `momentum` | 871 | 8249 | 299/871 (34%) | -55.40 | -62.44 | -0.007 | 55.92 | 735 |
| `mean_reversion_inverse` | 852 | 7110 | 242/852 (28%) | -55.88 | -66.64 | -0.008 | 56.43 | 750 |
| `edge_momentum_inverse` | 829 | 8046 | 344/829 (41%) | -60.51 | -59.54 | -0.007 | 60.89 | 256 |
| `momentum_inverse` | 958 | 15534 | 411/958 (43%) | -74.10 | -116.86 | -0.005 | 74.96 | 414 |
| `mean_reversion` | 948 | 13568 | 402/948 (42%) | -76.85 | -106.89 | -0.006 | 76.93 | 448 |
| `trend_following` | 940 | 9076 | 235/940 (25%) | -113.31 | -93.46 | -0.013 | 113.41 | 148 |

### Last run (33 markets, `run-20270101-0709.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `vol_breakout_inverse` | 32 | 65 | 19/32 (59%) | +2.84 | +0.84 | +0.044 | 1.38 | 4 |
| `fair_value_v3_no` | 10 | 10 | 7/10 (70%) | +1.72 | +0.71 | +0.172 | 0.63 | 0 |
| `cheap_reversal` | 8 | 8 | 3/8 (38%) | +1.35 | -0.65 | +0.169 | 0.39 | 3 |
| `cheap_reversal_no` | 7 | 7 | 2/7 (29%) | +1.24 | -0.76 | +0.177 | 0.42 | 3 |
| `fair_value_v2_no` | 16 | 16 | 8/16 (50%) | +1.18 | +0.17 | +0.074 | 1.41 | 1 |
| `late_lockin_no` | 1 | 1 | 1/1 (100%) | +0.97 | -0.03 | +0.971 | 0.00 | 1 |
| `vol_breakout` | 25 | 42 | 8/25 (32%) | +0.52 | -0.48 | +0.012 | 0.97 | 16 |
| `fair_value_v4` | 11 | 11 | 8/11 (73%) | +0.49 | +0.49 | +0.044 | 0.92 | 1 |
| `fair_value_v3` | 11 | 11 | 6/11 (55%) | +0.41 | +0.40 | +0.037 | 1.61 | 1 |
| `fair_value_no` | 16 | 16 | 7/16 (44%) | +0.31 | +0.30 | +0.019 | 1.71 | 4 |
| `dip_bump_turn` | 10 | 10 | 8/10 (80%) | +0.25 | +0.25 | +0.025 | 0.41 | 0 |
| `early_stable` | 1 | 1 | 1/1 (100%) | +0.16 | +0.16 | +0.160 | 0.00 | 0 |
| `late_lockin` | 4 | 4 | 2/4 (50%) | +0.11 | +0.11 | +0.027 | 0.89 | 1 |
| `dip_bump_turn_no` | 13 | 13 | 9/13 (69%) | +0.04 | +0.04 | +0.003 | 0.58 | 0 |
| `dip_bump` | 17 | 17 | 11/17 (65%) | -0.16 | -0.16 | -0.009 | 0.67 | 0 |
| `early_stable_inverse` | 1 | 1 | 0/1 (0%) | -0.18 | -0.18 | -0.180 | 0.18 | 0 |
| `fair_value_v4_no` | 10 | 10 | 5/10 (50%) | -0.23 | -0.23 | -0.023 | 1.52 | 0 |
| `dip_bump_no` | 21 | 21 | 13/21 (62%) | -0.50 | -0.50 | -0.024 | 0.87 | 0 |
| `trend_following_inverse` | 32 | 238 | 11/32 (34%) | -0.60 | -2.60 | -0.003 | 1.64 | 0 |
| `edge_trend_following_inverse` | 26 | 120 | 7/26 (27%) | -0.62 | -1.62 | -0.005 | 1.03 | 0 |
| `momentum` | 30 | 319 | 12/30 (40%) | -1.00 | -1.00 | -0.003 | 1.84 | 25 |
| `fair_value_v2` | 18 | 18 | 6/18 (33%) | -1.37 | -0.38 | -0.076 | 2.42 | 0 |
| `mean_reversion_inverse` | 31 | 392 | 8/31 (26%) | -1.39 | -3.39 | -0.004 | 1.75 | 26 |
| `edge_momentum` | 28 | 172 | 9/28 (32%) | -1.45 | -1.45 | -0.009 | 1.52 | 21 |
| `fair_value` | 20 | 20 | 7/20 (35%) | -1.53 | -0.54 | -0.076 | 2.35 | 4 |
| `edge_momentum_inverse` | 30 | 369 | 12/30 (40%) | -1.82 | -2.82 | -0.005 | 1.97 | 6 |
| `edge_trend_following` | 25 | 135 | 10/25 (40%) | -1.82 | -0.82 | -0.013 | 1.86 | 0 |
| `edge_mean_reversion_inverse` | 27 | 320 | 8/27 (30%) | -2.33 | -2.33 | -0.007 | 2.46 | 18 |
| `momentum_inverse` | 33 | 585 | 14/33 (42%) | -2.39 | -6.39 | -0.004 | 3.40 | 11 |
| `edge_mean_reversion` | 27 | 459 | 12/27 (44%) | -3.26 | -4.26 | -0.007 | 3.26 | 4 |
| `trend_following` | 32 | 249 | 11/32 (34%) | -3.58 | -1.58 | -0.014 | 3.81 | 2 |
| `mean_reversion` | 32 | 712 | 11/32 (34%) | -4.35 | -6.35 | -0.006 | 4.43 | 18 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
