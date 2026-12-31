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

**27 runs, 859 markets observed** (2026-12-20 22:21 UTC to 2026-12-31 01:25 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (300 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (859 markets, 27 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 335 | 335 | 180/335 (54%) | +38.16 | +4.62 | +0.114 | 4.89 | 48 |
| `fair_value_v2_no` | 352 | 352 | 180/352 (51%) | +30.90 | -6.02 | +0.088 | 3.66 | 57 |
| `late_lockin_no` | 67 | 67 | 59/67 (88%) | +30.79 | +0.98 | +0.460 | 0.85 | 23 |
| `late_lockin` | 78 | 78 | 71/78 (91%) | +30.08 | -0.03 | +0.386 | 0.92 | 21 |
| `fair_value` | 467 | 467 | 214/467 (46%) | +29.42 | -9.19 | +0.063 | 6.77 | 106 |
| `fair_value_no` | 451 | 451 | 204/451 (45%) | +27.04 | -9.93 | +0.060 | 4.15 | 129 |
| `fair_value_v3` | 212 | 212 | 139/212 (66%) | +23.33 | +3.83 | +0.110 | 4.26 | 24 |
| `cheap_reversal_no` | 174 | 174 | 64/174 (37%) | +22.74 | -1.26 | +0.131 | 0.92 | 37 |
| `cheap_reversal` | 173 | 173 | 56/173 (32%) | +21.82 | -7.18 | +0.126 | 1.63 | 37 |
| `fair_value_v3_no` | 214 | 214 | 135/214 (63%) | +17.39 | -5.48 | +0.081 | 4.04 | 25 |
| `vol_breakout` | 759 | 1599 | 339/759 (45%) | +10.81 | -13.32 | +0.007 | 4.88 | 257 |
| `early_stable` | 1 | 1 | 1/1 (100%) | +0.08 | +0.08 | +0.080 | 0.00 | 0 |
| `early_stable_inverse` | 1 | 1 | 0/1 (0%) | -0.10 | -0.10 | -0.100 | 0.10 | 0 |
| `vol_breakout_inverse` | 835 | 1885 | 425/835 (51%) | -2.07 | -14.18 | -0.001 | 11.73 | 119 |
| `fair_value_v4_no` | 214 | 214 | 125/214 (58%) | -4.11 | -4.11 | -0.019 | 5.88 | 24 |
| `fair_value_v4` | 212 | 212 | 127/212 (60%) | -4.30 | -4.30 | -0.020 | 5.12 | 23 |
| `dip_bump_turn_no` | 261 | 261 | 144/261 (55%) | -4.74 | -4.74 | -0.018 | 5.57 | 2 |
| `dip_bump_turn` | 261 | 261 | 156/261 (60%) | -5.87 | -5.87 | -0.022 | 6.19 | 1 |
| `dip_bump` | 569 | 569 | 395/569 (69%) | -8.12 | -8.12 | -0.014 | 9.00 | 5 |
| `dip_bump_no` | 588 | 588 | 400/588 (68%) | -12.15 | -12.15 | -0.021 | 13.47 | 6 |
| `edge_mean_reversion` | 714 | 6205 | 312/714 (44%) | -12.29 | -46.29 | -0.002 | 19.40 | 69 |
| `edge_momentum` | 625 | 4054 | 189/625 (30%) | -25.53 | -31.54 | -0.006 | 26.66 | 432 |
| `edge_trend_following_inverse` | 621 | 3692 | 232/621 (37%) | -26.09 | -26.09 | -0.007 | 26.40 | 0 |
| `edge_trend_following` | 593 | 3529 | 160/593 (27%) | -37.37 | -38.41 | -0.011 | 37.66 | 59 |
| `edge_mean_reversion_inverse` | 670 | 4257 | 211/670 (31%) | -39.79 | -39.81 | -0.009 | 40.31 | 389 |
| `trend_following_inverse` | 853 | 8299 | 293/853 (34%) | -41.21 | -67.21 | -0.005 | 41.53 | 0 |
| `momentum` | 781 | 7481 | 269/781 (34%) | -51.63 | -56.68 | -0.007 | 52.68 | 656 |
| `mean_reversion_inverse` | 763 | 6375 | 215/763 (28%) | -52.08 | -60.84 | -0.008 | 53.31 | 666 |
| `edge_momentum_inverse` | 746 | 7150 | 309/746 (41%) | -53.24 | -51.27 | -0.007 | 53.57 | 231 |
| `mean_reversion` | 850 | 11952 | 367/850 (43%) | -65.03 | -90.07 | -0.005 | 65.03 | 396 |
| `momentum_inverse` | 859 | 13901 | 366/859 (43%) | -66.60 | -101.36 | -0.005 | 66.79 | 374 |
| `trend_following` | 842 | 8176 | 208/842 (25%) | -101.68 | -85.82 | -0.012 | 101.68 | 135 |

### Last run (33 markets, `run-20261230-1940.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_no` | 20 | 20 | 10/20 (50%) | +3.67 | +0.67 | +0.184 | 0.94 | 3 |
| `fair_value_v2_no` | 13 | 13 | 7/13 (54%) | +2.66 | -0.34 | +0.205 | 0.72 | 2 |
| `late_lockin` | 3 | 3 | 3/3 (100%) | +2.10 | +0.10 | +0.699 | 0.00 | 0 |
| `fair_value_v2` | 9 | 9 | 5/9 (56%) | +1.99 | -1.01 | +0.221 | 0.63 | 1 |
| `edge_mean_reversion` | 25 | 177 | 13/25 (52%) | +1.81 | -1.19 | +0.010 | 1.00 | 0 |
| `cheap_reversal` | 6 | 6 | 3/6 (50%) | +1.76 | +0.76 | +0.293 | 0.06 | 0 |
| `fair_value` | 16 | 16 | 7/16 (44%) | +1.57 | -0.44 | +0.098 | 1.21 | 2 |
| `late_lockin_no` | 5 | 5 | 4/5 (80%) | +1.32 | -0.68 | +0.265 | 0.50 | 0 |
| `vol_breakout_inverse` | 33 | 69 | 17/33 (52%) | +1.11 | -0.89 | +0.016 | 2.66 | 6 |
| `fair_value_v4_no` | 5 | 5 | 5/5 (100%) | +0.96 | +0.96 | +0.192 | 0.00 | 0 |
| `vol_breakout` | 30 | 61 | 15/30 (50%) | +0.78 | -0.22 | +0.013 | 1.92 | 9 |
| `fair_value_v3` | 4 | 4 | 3/4 (75%) | +0.73 | -0.27 | +0.182 | 0.52 | 0 |
| `fair_value_v4` | 4 | 4 | 4/4 (100%) | +0.67 | +0.67 | +0.167 | 0.00 | 0 |
| `cheap_reversal_no` | 9 | 9 | 6/9 (67%) | +0.62 | +0.62 | +0.069 | 0.15 | 1 |
| `fair_value_v3_no` | 5 | 5 | 3/5 (60%) | +0.26 | +0.26 | +0.052 | 0.48 | 0 |
| `early_stable` | 1 | 1 | 1/1 (100%) | +0.08 | +0.08 | +0.080 | 0.00 | 0 |
| `edge_momentum` | 22 | 96 | 6/22 (27%) | +0.07 | +0.07 | +0.001 | 0.37 | 20 |
| `momentum` | 29 | 191 | 10/29 (34%) | -0.04 | -0.04 | -0.000 | 0.82 | 32 |
| `early_stable_inverse` | 1 | 1 | 0/1 (0%) | -0.10 | -0.10 | -0.100 | 0.10 | 0 |
| `dip_bump` | 16 | 16 | 10/16 (62%) | -0.17 | -0.17 | -0.011 | 0.46 | 0 |
| `dip_bump_turn` | 7 | 7 | 5/7 (71%) | -0.33 | -0.33 | -0.047 | 0.55 | 0 |
| `dip_bump_turn_no` | 9 | 9 | 4/9 (44%) | -0.49 | -0.49 | -0.055 | 0.54 | 0 |
| `edge_trend_following_inverse` | 20 | 121 | 10/20 (50%) | -0.52 | -0.52 | -0.004 | 1.01 | 0 |
| `edge_trend_following` | 19 | 119 | 5/19 (26%) | -1.18 | -1.18 | -0.010 | 1.47 | 2 |
| `mean_reversion_inverse` | 30 | 224 | 8/30 (27%) | -1.31 | -1.31 | -0.006 | 2.34 | 27 |
| `mean_reversion` | 32 | 444 | 16/32 (50%) | -1.41 | -4.41 | -0.003 | 2.04 | 15 |
| `dip_bump_no` | 26 | 26 | 16/26 (62%) | -1.51 | -1.51 | -0.058 | 2.15 | 1 |
| `trend_following_inverse` | 33 | 326 | 13/33 (39%) | -1.58 | -2.58 | -0.005 | 2.57 | 0 |
| `edge_momentum_inverse` | 28 | 224 | 12/28 (43%) | -2.31 | -2.31 | -0.010 | 2.87 | 7 |
| `edge_mean_reversion_inverse` | 22 | 101 | 4/22 (18%) | -2.87 | -2.87 | -0.028 | 3.06 | 16 |
| `momentum_inverse` | 33 | 564 | 13/33 (39%) | -2.95 | -4.95 | -0.005 | 4.28 | 14 |
| `trend_following` | 32 | 336 | 8/32 (25%) | -3.79 | -3.79 | -0.011 | 3.79 | 6 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
