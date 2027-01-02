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

**32 runs, 1024 markets observed** (2026-12-20 22:21 UTC to 2027-01-02 12:25 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (300 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (1024 markets, 32 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 406 | 406 | 213/406 (52%) | +41.90 | +2.32 | +0.103 | 5.44 | 62 |
| `late_lockin` | 94 | 94 | 84/94 (89%) | +38.01 | +0.90 | +0.404 | 0.92 | 26 |
| `fair_value_no` | 535 | 535 | 248/535 (46%) | +37.29 | -7.74 | +0.070 | 4.15 | 148 |
| `fair_value_v2_no` | 414 | 414 | 211/414 (51%) | +36.66 | -8.28 | +0.088 | 3.66 | 68 |
| `late_lockin_no` | 80 | 80 | 69/80 (86%) | +36.02 | +1.20 | +0.450 | 0.95 | 26 |
| `fair_value` | 565 | 565 | 256/565 (45%) | +34.59 | -8.06 | +0.061 | 6.77 | 128 |
| `cheap_reversal_no` | 206 | 206 | 80/206 (39%) | +32.21 | -0.79 | +0.156 | 0.92 | 49 |
| `cheap_reversal` | 211 | 211 | 70/211 (33%) | +29.30 | -7.70 | +0.139 | 1.63 | 50 |
| `fair_value_v3` | 259 | 259 | 167/259 (64%) | +26.76 | +4.23 | +0.103 | 4.26 | 30 |
| `fair_value_v3_no` | 252 | 252 | 162/252 (64%) | +24.48 | -5.42 | +0.097 | 4.04 | 34 |
| `vol_breakout` | 895 | 1876 | 399/895 (45%) | +16.72 | -13.42 | +0.009 | 4.88 | 318 |
| `early_stable` | 2 | 2 | 2/2 (100%) | +0.24 | +0.24 | +0.120 | 0.00 | 0 |
| `vol_breakout_inverse` | 996 | 2226 | 515/996 (52%) | -0.06 | -18.19 | -0.000 | 11.73 | 150 |
| `early_stable_inverse` | 2 | 2 | 0/2 (0%) | -0.28 | -0.28 | -0.140 | 0.28 | 0 |
| `fair_value_v4_no` | 252 | 252 | 147/252 (58%) | -4.56 | -4.56 | -0.018 | 5.88 | 33 |
| `dip_bump_turn_no` | 303 | 303 | 166/303 (55%) | -5.44 | -5.44 | -0.018 | 6.11 | 2 |
| `dip_bump_turn` | 303 | 303 | 182/303 (60%) | -6.08 | -6.08 | -0.020 | 6.73 | 1 |
| `fair_value_v4` | 259 | 259 | 153/259 (59%) | -6.48 | -6.48 | -0.025 | 7.31 | 27 |
| `dip_bump` | 681 | 681 | 470/681 (69%) | -8.27 | -8.27 | -0.012 | 10.05 | 8 |
| `dip_bump_no` | 692 | 692 | 470/692 (68%) | -14.01 | -14.01 | -0.020 | 15.66 | 7 |
| `edge_mean_reversion` | 849 | 7698 | 370/849 (44%) | -16.30 | -60.30 | -0.002 | 24.78 | 89 |
| `edge_momentum` | 753 | 4860 | 232/753 (31%) | -28.34 | -36.35 | -0.006 | 28.34 | 521 |
| `edge_trend_following_inverse` | 743 | 4412 | 262/743 (35%) | -35.25 | -36.25 | -0.008 | 35.73 | 0 |
| `edge_trend_following` | 709 | 4278 | 193/709 (27%) | -43.16 | -43.20 | -0.010 | 43.16 | 70 |
| `trend_following_inverse` | 1015 | 9813 | 349/1015 (34%) | -46.29 | -83.29 | -0.005 | 47.63 | 0 |
| `edge_mean_reversion_inverse` | 799 | 5190 | 254/799 (32%) | -46.73 | -46.75 | -0.009 | 47.05 | 484 |
| `mean_reversion_inverse` | 906 | 7472 | 259/906 (29%) | -57.89 | -69.65 | -0.008 | 58.10 | 809 |
| `momentum` | 933 | 8827 | 309/933 (33%) | -62.08 | -69.13 | -0.007 | 62.35 | 788 |
| `edge_momentum_inverse` | 887 | 8691 | 362/887 (41%) | -67.10 | -66.13 | -0.008 | 67.33 | 278 |
| `momentum_inverse` | 1024 | 16696 | 435/1024 (42%) | -77.22 | -126.98 | -0.005 | 78.85 | 449 |
| `mean_reversion` | 1014 | 14573 | 430/1014 (42%) | -80.73 | -116.78 | -0.005 | 83.94 | 476 |
| `trend_following` | 1005 | 9727 | 250/1005 (25%) | -119.99 | -98.15 | -0.012 | 119.99 | 160 |

### Last run (33 markets, `run-20270102-0640.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 16 | 16 | 12/16 (75%) | +5.96 | +2.95 | +0.372 | 0.71 | 4 |
| `fair_value` | 21 | 21 | 13/21 (62%) | +4.91 | +2.90 | +0.234 | 1.21 | 4 |
| `cheap_reversal_no` | 8 | 8 | 5/8 (62%) | +3.82 | -0.18 | +0.477 | 0.19 | 2 |
| `fair_value_no` | 17 | 17 | 11/17 (65%) | +3.68 | -2.33 | +0.216 | 1.06 | 2 |
| `edge_mean_reversion` | 26 | 300 | 16/26 (62%) | +3.19 | -0.81 | +0.011 | 1.58 | 5 |
| `fair_value_v2_no` | 12 | 12 | 8/12 (67%) | +3.09 | -1.91 | +0.258 | 0.72 | 2 |
| `late_lockin_no` | 4 | 4 | 4/4 (100%) | +3.08 | +0.08 | +0.770 | 0.00 | 0 |
| `late_lockin` | 3 | 3 | 3/3 (100%) | +3.00 | -0.00 | +0.999 | 0.00 | 0 |
| `vol_breakout` | 29 | 56 | 17/29 (59%) | +2.73 | +1.72 | +0.049 | 1.62 | 15 |
| `cheap_reversal` | 7 | 7 | 5/7 (71%) | +2.42 | +0.42 | +0.346 | 0.24 | 3 |
| `mean_reversion` | 33 | 506 | 19/33 (58%) | +2.15 | -1.85 | +0.004 | 1.52 | 18 |
| `fair_value_v3` | 13 | 13 | 8/13 (62%) | +1.95 | +0.94 | +0.150 | 0.70 | 1 |
| `fair_value_v3_no` | 8 | 8 | 6/8 (75%) | +1.81 | -2.19 | +0.226 | 0.72 | 3 |
| `dip_bump` | 24 | 24 | 18/24 (75%) | +0.91 | +0.91 | +0.038 | 0.24 | 1 |
| `momentum_inverse` | 33 | 572 | 14/33 (42%) | +0.65 | -5.35 | +0.001 | 1.27 | 14 |
| `trend_following_inverse` | 33 | 329 | 14/33 (42%) | +0.61 | -4.39 | +0.002 | 0.99 | 0 |
| `dip_bump_turn` | 10 | 10 | 7/10 (70%) | +0.23 | +0.23 | +0.023 | 0.21 | 0 |
| `dip_bump_no` | 25 | 25 | 19/25 (76%) | -0.08 | -0.08 | -0.003 | 0.65 | 0 |
| `dip_bump_turn_no` | 7 | 7 | 4/7 (57%) | -0.48 | -0.48 | -0.069 | 0.69 | 0 |
| `vol_breakout_inverse` | 32 | 70 | 15/32 (47%) | -0.54 | -1.54 | -0.008 | 1.50 | 10 |
| `fair_value_v4` | 13 | 13 | 6/13 (46%) | -0.58 | -0.58 | -0.045 | 1.05 | 0 |
| `fair_value_v4_no` | 8 | 8 | 4/8 (50%) | -0.60 | -0.60 | -0.075 | 0.60 | 3 |
| `edge_momentum` | 26 | 160 | 10/26 (38%) | -0.68 | -0.68 | -0.004 | 1.17 | 20 |
| `edge_trend_following` | 27 | 182 | 9/27 (33%) | -0.95 | -0.95 | -0.005 | 1.01 | 2 |
| `mean_reversion_inverse` | 27 | 193 | 6/27 (22%) | -1.58 | -2.58 | -0.008 | 1.74 | 27 |
| `edge_mean_reversion_inverse` | 24 | 144 | 5/24 (21%) | -2.30 | -2.30 | -0.016 | 2.30 | 19 |
| `momentum` | 33 | 255 | 5/33 (15%) | -2.38 | -2.38 | -0.009 | 2.95 | 30 |
| `edge_momentum_inverse` | 29 | 326 | 9/29 (31%) | -2.64 | -2.64 | -0.008 | 2.64 | 10 |
| `edge_trend_following_inverse` | 27 | 177 | 7/27 (26%) | -2.76 | -2.76 | -0.016 | 2.94 | 0 |
| `trend_following` | 33 | 313 | 10/33 (30%) | -3.58 | -1.60 | -0.011 | 3.58 | 7 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
