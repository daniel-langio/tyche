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

**19 runs, 595 markets observed** (2026-12-20 22:21 UTC to 2026-12-27 19:15 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (595 markets, 19 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 238 | 238 | 131/238 (55%) | +27.23 | +4.73 | +0.114 | 3.17 | 37 |
| `late_lockin` | 57 | 57 | 54/57 (95%) | +21.89 | -0.21 | +0.384 | 0.92 | 12 |
| `fair_value` | 330 | 330 | 157/330 (48%) | +21.78 | -3.77 | +0.066 | 3.96 | 74 |
| `late_lockin_no` | 47 | 47 | 42/47 (89%) | +20.06 | +1.26 | +0.427 | 0.85 | 14 |
| `fair_value_v3` | 156 | 156 | 103/156 (66%) | +17.50 | +5.04 | +0.112 | 4.26 | 14 |
| `fair_value_v2_no` | 235 | 235 | 117/235 (50%) | +14.96 | -5.16 | +0.064 | 3.66 | 42 |
| `fair_value_no` | 307 | 307 | 136/307 (44%) | +13.93 | -9.22 | +0.045 | 4.15 | 98 |
| `cheap_reversal_no` | 107 | 107 | 39/107 (36%) | +13.25 | +0.25 | +0.124 | 0.91 | 31 |
| `cheap_reversal` | 117 | 117 | 33/117 (28%) | +12.43 | -7.58 | +0.106 | 1.63 | 29 |
| `fair_value_v3_no` | 142 | 142 | 86/142 (61%) | +7.13 | -6.96 | +0.050 | 4.04 | 19 |
| `vol_breakout` | 533 | 1134 | 237/533 (44%) | +5.16 | -11.95 | +0.004 | 4.88 | 177 |
| `dip_bump_turn_no` | 180 | 180 | 104/180 (58%) | -2.43 | -2.43 | -0.013 | 3.74 | 0 |
| `dip_bump` | 397 | 397 | 285/397 (72%) | -2.73 | -2.73 | -0.007 | 4.01 | 5 |
| `vol_breakout_inverse` | 581 | 1330 | 293/581 (50%) | -3.06 | -7.13 | -0.002 | 9.69 | 83 |
| `fair_value_v4` | 156 | 156 | 90/156 (58%) | -3.65 | -3.65 | -0.023 | 4.94 | 13 |
| `dip_bump_turn` | 182 | 182 | 107/182 (59%) | -4.07 | -4.07 | -0.022 | 4.61 | 0 |
| `fair_value_v4_no` | 142 | 142 | 79/142 (56%) | -4.81 | -4.81 | -0.034 | 5.43 | 18 |
| `dip_bump_no` | 407 | 407 | 288/407 (71%) | -4.83 | -4.83 | -0.012 | 7.33 | 4 |
| `edge_mean_reversion` | 499 | 4373 | 219/499 (44%) | -5.68 | -27.68 | -0.001 | 10.56 | 55 |
| `edge_trend_following_inverse` | 443 | 2641 | 162/443 (37%) | -18.74 | -18.74 | -0.007 | 19.04 | 0 |
| `edge_momentum` | 439 | 2820 | 132/439 (30%) | -20.23 | -25.24 | -0.007 | 20.23 | 315 |
| `edge_trend_following` | 418 | 2481 | 110/418 (26%) | -27.17 | -28.21 | -0.011 | 27.31 | 43 |
| `trend_following_inverse` | 594 | 5837 | 202/594 (34%) | -30.65 | -46.64 | -0.005 | 30.96 | 0 |
| `edge_mean_reversion_inverse` | 477 | 3041 | 145/477 (30%) | -33.34 | -32.35 | -0.011 | 33.66 | 262 |
| `edge_momentum_inverse` | 524 | 5107 | 214/524 (41%) | -34.19 | -31.21 | -0.007 | 34.42 | 154 |
| `momentum` | 542 | 5188 | 186/542 (34%) | -34.67 | -38.71 | -0.007 | 35.16 | 454 |
| `mean_reversion` | 591 | 8524 | 255/591 (43%) | -39.98 | -56.02 | -0.005 | 40.05 | 271 |
| `mean_reversion_inverse` | 530 | 4430 | 142/530 (27%) | -43.91 | -47.67 | -0.010 | 44.45 | 459 |
| `momentum_inverse` | 595 | 9771 | 248/595 (42%) | -49.24 | -68.29 | -0.005 | 49.48 | 244 |
| `trend_following` | 584 | 5654 | 150/584 (26%) | -67.27 | -59.37 | -0.012 | 67.27 | 99 |

### Last run (33 markets, `run-20261227-1332.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `late_lockin_no` | 8 | 8 | 7/8 (88%) | +3.27 | -0.47 | +0.409 | 0.22 | 0 |
| `fair_value_no` | 28 | 28 | 13/28 (46%) | +1.03 | -0.98 | +0.037 | 1.74 | 4 |
| `fair_value_v2_no` | 17 | 17 | 10/17 (59%) | +0.90 | -1.11 | +0.053 | 1.51 | 2 |
| `dip_bump_no` | 25 | 25 | 22/25 (88%) | +0.90 | +0.90 | +0.036 | 0.41 | 0 |
| `fair_value_v3_no` | 16 | 16 | 10/16 (62%) | +0.70 | -0.31 | +0.044 | 1.59 | 1 |
| `vol_breakout` | 27 | 50 | 10/27 (37%) | +0.50 | +0.50 | +0.010 | 1.01 | 16 |
| `dip_bump_turn_no` | 10 | 10 | 7/10 (70%) | +0.36 | +0.36 | +0.036 | 0.10 | 0 |
| `dip_bump_turn` | 11 | 11 | 6/11 (55%) | +0.16 | +0.16 | +0.015 | 0.16 | 0 |
| `cheap_reversal_no` | 7 | 7 | 1/7 (14%) | -0.06 | -0.06 | -0.008 | 0.69 | 6 |
| `cheap_reversal` | 2 | 2 | 0/2 (0%) | -0.26 | -0.26 | -0.129 | 0.26 | 1 |
| `mean_reversion_inverse` | 30 | 240 | 13/30 (43%) | -0.33 | -1.07 | -0.001 | 1.41 | 30 |
| `late_lockin` | 2 | 2 | 1/2 (50%) | -0.43 | -0.44 | -0.215 | 0.51 | 0 |
| `fair_value_v3` | 12 | 12 | 6/12 (50%) | -0.54 | +1.13 | -0.045 | 2.80 | 1 |
| `edge_trend_following` | 27 | 108 | 9/27 (33%) | -0.69 | -0.69 | -0.006 | 0.89 | 1 |
| `vol_breakout_inverse` | 32 | 69 | 16/32 (50%) | -0.75 | -2.75 | -0.011 | 2.47 | 6 |
| `fair_value_v2` | 17 | 17 | 7/17 (41%) | -0.82 | +0.84 | -0.048 | 3.13 | 2 |
| `fair_value_v4` | 12 | 12 | 7/12 (58%) | -0.89 | -0.89 | -0.074 | 1.69 | 1 |
| `edge_momentum` | 23 | 117 | 6/23 (26%) | -1.05 | -1.05 | -0.009 | 1.09 | 20 |
| `fair_value_v4_no` | 16 | 16 | 8/16 (50%) | -1.11 | -1.11 | -0.069 | 1.99 | 1 |
| `dip_bump` | 26 | 26 | 16/26 (62%) | -1.23 | -1.23 | -0.047 | 1.77 | 0 |
| `edge_trend_following_inverse` | 27 | 121 | 7/27 (26%) | -1.26 | -1.26 | -0.011 | 1.26 | 0 |
| `momentum` | 30 | 260 | 9/30 (30%) | -1.31 | -1.31 | -0.005 | 1.53 | 27 |
| `fair_value` | 22 | 22 | 8/22 (36%) | -1.58 | +0.09 | -0.072 | 3.96 | 4 |
| `trend_following_inverse` | 33 | 338 | 8/33 (24%) | -1.65 | -3.65 | -0.005 | 1.82 | 0 |
| `edge_mean_reversion_inverse` | 27 | 177 | 12/27 (44%) | -2.26 | -2.26 | -0.013 | 2.26 | 13 |
| `edge_mean_reversion` | 29 | 224 | 10/29 (34%) | -2.40 | -2.40 | -0.011 | 2.44 | 1 |
| `trend_following` | 33 | 330 | 8/33 (24%) | -3.64 | -2.64 | -0.011 | 3.78 | 6 |
| `edge_momentum_inverse` | 29 | 242 | 10/29 (34%) | -3.70 | -3.70 | -0.015 | 3.70 | 4 |
| `momentum_inverse` | 33 | 536 | 13/33 (39%) | -5.11 | -7.11 | -0.009 | 5.40 | 14 |
| `mean_reversion` | 31 | 475 | 12/31 (39%) | -5.69 | -5.69 | -0.012 | 5.76 | 20 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
