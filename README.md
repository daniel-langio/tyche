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

**22 runs, 694 markets observed** (2026-12-20 22:21 UTC to 2026-12-28 21:15 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (694 markets, 22 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 278 | 278 | 148/278 (53%) | +28.74 | +4.23 | +0.103 | 4.89 | 40 |
| `fair_value_v2_no` | 277 | 277 | 146/277 (53%) | +25.18 | -3.67 | +0.091 | 3.66 | 49 |
| `late_lockin_no` | 54 | 54 | 49/54 (91%) | +24.71 | +1.91 | +0.458 | 0.85 | 19 |
| `late_lockin` | 67 | 67 | 61/67 (91%) | +24.46 | -0.64 | +0.365 | 0.92 | 17 |
| `fair_value` | 384 | 384 | 175/384 (46%) | +22.00 | -7.57 | +0.057 | 6.77 | 88 |
| `fair_value_no` | 359 | 359 | 166/359 (46%) | +21.51 | -8.38 | +0.060 | 4.15 | 112 |
| `cheap_reversal_no` | 131 | 131 | 49/131 (37%) | +19.24 | -0.76 | +0.147 | 0.91 | 33 |
| `fair_value_v3` | 178 | 178 | 114/178 (64%) | +17.44 | +3.97 | +0.098 | 4.26 | 17 |
| `cheap_reversal` | 143 | 143 | 44/143 (31%) | +15.85 | -7.15 | +0.111 | 1.63 | 33 |
| `fair_value_v3_no` | 174 | 174 | 110/174 (63%) | +13.98 | -5.84 | +0.080 | 4.04 | 24 |
| `vol_breakout` | 615 | 1312 | 268/615 (44%) | +5.05 | -14.06 | +0.004 | 4.88 | 205 |
| `vol_breakout_inverse` | 675 | 1536 | 345/675 (51%) | -1.60 | -9.67 | -0.001 | 9.69 | 97 |
| `dip_bump_turn_no` | 204 | 204 | 115/204 (56%) | -3.07 | -3.07 | -0.015 | 3.74 | 1 |
| `fair_value_v4` | 178 | 178 | 106/178 (60%) | -3.28 | -3.28 | -0.018 | 4.94 | 16 |
| `fair_value_v4_no` | 174 | 174 | 100/174 (57%) | -4.33 | -4.33 | -0.025 | 5.43 | 23 |
| `dip_bump_turn` | 222 | 222 | 133/222 (60%) | -4.35 | -4.35 | -0.020 | 5.25 | 1 |
| `dip_bump` | 472 | 472 | 333/472 (71%) | -5.61 | -5.61 | -0.012 | 7.37 | 5 |
| `dip_bump_no` | 464 | 464 | 325/464 (70%) | -6.52 | -6.52 | -0.014 | 8.22 | 4 |
| `edge_mean_reversion` | 582 | 5128 | 252/582 (43%) | -11.69 | -36.69 | -0.002 | 16.86 | 59 |
| `edge_trend_following_inverse` | 514 | 3075 | 192/514 (37%) | -21.69 | -21.69 | -0.007 | 22.05 | 0 |
| `edge_momentum` | 510 | 3334 | 148/510 (29%) | -26.50 | -31.51 | -0.008 | 26.53 | 359 |
| `edge_trend_following` | 490 | 2936 | 128/490 (26%) | -31.43 | -32.47 | -0.011 | 31.43 | 49 |
| `edge_mean_reversion_inverse` | 550 | 3542 | 175/550 (32%) | -34.26 | -34.27 | -0.010 | 35.07 | 313 |
| `trend_following_inverse` | 692 | 6795 | 238/692 (34%) | -34.52 | -54.51 | -0.005 | 34.83 | 0 |
| `edge_momentum_inverse` | 609 | 5943 | 256/609 (42%) | -40.00 | -38.03 | -0.007 | 40.45 | 194 |
| `mean_reversion_inverse` | 617 | 5159 | 174/617 (28%) | -44.77 | -51.53 | -0.009 | 45.30 | 536 |
| `momentum` | 636 | 6147 | 209/636 (33%) | -47.07 | -51.12 | -0.008 | 47.34 | 524 |
| `momentum_inverse` | 694 | 11310 | 301/694 (43%) | -49.53 | -77.29 | -0.004 | 51.39 | 300 |
| `mean_reversion` | 689 | 9751 | 289/689 (42%) | -55.34 | -71.39 | -0.006 | 56.33 | 311 |
| `trend_following` | 683 | 6646 | 167/683 (24%) | -80.92 | -69.03 | -0.012 | 81.10 | 112 |

### Last run (33 markets, `run-20261228-1532.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v3_no` | 14 | 14 | 10/14 (71%) | +2.63 | +0.91 | +0.188 | 0.69 | 0 |
| `fair_value_v2_no` | 14 | 14 | 9/14 (64%) | +2.24 | +0.52 | +0.160 | 0.60 | 1 |
| `fair_value` | 21 | 21 | 10/21 (48%) | +2.17 | -0.85 | +0.103 | 1.08 | 6 |
| `late_lockin` | 3 | 3 | 3/3 (100%) | +1.63 | -0.37 | +0.543 | 0.00 | 2 |
| `cheap_reversal` | 10 | 10 | 4/10 (40%) | +1.60 | -0.40 | +0.160 | 0.19 | 3 |
| `fair_value_no` | 16 | 16 | 8/16 (50%) | +1.16 | +0.44 | +0.072 | 1.06 | 5 |
| `fair_value_v4` | 11 | 11 | 9/11 (82%) | +0.71 | +0.71 | +0.065 | 0.77 | 1 |
| `cheap_reversal_no` | 10 | 10 | 2/10 (20%) | +0.63 | -0.37 | +0.063 | 0.26 | 1 |
| `vol_breakout_inverse` | 33 | 77 | 16/33 (48%) | +0.55 | -0.46 | +0.007 | 1.22 | 4 |
| `dip_bump_turn` | 10 | 10 | 8/10 (80%) | +0.54 | +0.54 | +0.054 | 0.09 | 1 |
| `fair_value_v2` | 18 | 18 | 8/18 (44%) | +0.49 | -1.52 | +0.027 | 1.40 | 0 |
| `dip_bump_no` | 25 | 25 | 21/25 (84%) | +0.44 | +0.44 | +0.018 | 0.47 | 0 |
| `edge_mean_reversion_inverse` | 27 | 175 | 12/27 (44%) | +0.13 | +0.13 | +0.001 | 0.71 | 19 |
| `fair_value_v4_no` | 14 | 14 | 9/14 (64%) | +0.11 | +0.11 | +0.008 | 1.13 | 0 |
| `late_lockin_no` | 1 | 1 | 1/1 (100%) | +0.02 | +0.02 | +0.021 | 0.00 | 3 |
| `dip_bump` | 26 | 26 | 19/26 (73%) | -0.04 | -0.04 | -0.002 | 1.06 | 0 |
| `mean_reversion_inverse` | 31 | 244 | 13/31 (42%) | -0.16 | -1.16 | -0.001 | 1.08 | 25 |
| `dip_bump_turn_no` | 9 | 9 | 6/9 (67%) | -0.20 | -0.20 | -0.022 | 0.52 | 1 |
| `momentum_inverse` | 33 | 496 | 19/33 (58%) | -0.30 | -2.01 | -0.001 | 2.41 | 18 |
| `fair_value_v3` | 11 | 11 | 5/11 (45%) | -0.59 | -2.59 | -0.054 | 1.72 | 1 |
| `vol_breakout` | 28 | 70 | 10/28 (36%) | -1.22 | -2.22 | -0.017 | 1.63 | 10 |
| `edge_trend_following` | 26 | 161 | 6/26 (23%) | -1.38 | -1.38 | -0.009 | 1.38 | 4 |
| `edge_mean_reversion` | 30 | 269 | 12/30 (40%) | -1.57 | -3.57 | -0.006 | 2.09 | 3 |
| `edge_trend_following_inverse` | 28 | 169 | 7/28 (25%) | -1.66 | -1.66 | -0.010 | 1.92 | 0 |
| `edge_momentum` | 24 | 173 | 5/24 (21%) | -2.21 | -2.21 | -0.013 | 2.24 | 20 |
| `trend_following` | 33 | 332 | 8/33 (24%) | -2.62 | -2.62 | -0.008 | 2.81 | 6 |
| `mean_reversion` | 33 | 404 | 13/33 (39%) | -3.24 | -5.24 | -0.008 | 4.23 | 13 |
| `edge_momentum_inverse` | 30 | 305 | 12/30 (40%) | -3.26 | -3.26 | -0.011 | 3.66 | 14 |
| `trend_following_inverse` | 33 | 328 | 9/33 (27%) | -3.68 | -3.68 | -0.011 | 3.89 | 0 |
| `momentum` | 32 | 265 | 4/32 (12%) | -3.77 | -3.77 | -0.014 | 3.77 | 26 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
