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

**11 runs, 331 markets observed** (2026-12-20 22:21 UTC to 2026-12-24 12:00 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (331 markets, 11 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 122 | 122 | 74/122 (61%) | +23.54 | +5.44 | +0.193 | 2.14 | 18 |
| `fair_value` | 175 | 175 | 88/175 (50%) | +16.18 | -0.97 | +0.092 | 2.96 | 35 |
| `fair_value_v3` | 76 | 76 | 55/76 (72%) | +15.10 | +4.01 | +0.199 | 1.11 | 6 |
| `late_lockin` | 37 | 37 | 35/37 (95%) | +14.94 | -0.12 | +0.404 | 0.92 | 7 |
| `fair_value_v2_no` | 119 | 119 | 61/119 (51%) | +9.77 | -1.31 | +0.082 | 3.57 | 19 |
| `cheap_reversal_no` | 58 | 58 | 26/58 (45%) | +9.14 | +1.14 | +0.158 | 0.32 | 12 |
| `late_lockin_no` | 24 | 24 | 20/24 (83%) | +8.43 | +0.40 | +0.351 | 0.85 | 9 |
| `fair_value_no` | 163 | 163 | 72/163 (44%) | +8.07 | -6.03 | +0.050 | 3.50 | 49 |
| `cheap_reversal` | 71 | 71 | 20/71 (28%) | +5.22 | -4.78 | +0.073 | 1.62 | 14 |
| `fair_value_v3_no` | 69 | 69 | 42/69 (61%) | +4.06 | -3.99 | +0.059 | 2.00 | 9 |
| `edge_mean_reversion` | 269 | 2465 | 125/269 (46%) | +3.69 | -9.31 | +0.002 | 4.07 | 23 |
| `vol_breakout_inverse` | 324 | 794 | 171/324 (53%) | +3.54 | +2.49 | +0.004 | 6.15 | 44 |
| `fair_value_v4_no` | 69 | 69 | 41/69 (59%) | -0.61 | -0.61 | -0.009 | 3.62 | 9 |
| `dip_bump_no` | 219 | 219 | 157/219 (72%) | -0.71 | -0.71 | -0.003 | 2.51 | 2 |
| `vol_breakout` | 301 | 693 | 131/301 (44%) | -0.80 | -11.89 | -0.001 | 4.88 | 87 |
| `dip_bump` | 226 | 226 | 163/226 (72%) | -1.25 | -1.25 | -0.005 | 3.62 | 1 |
| `dip_bump_turn` | 109 | 109 | 66/109 (61%) | -1.42 | -1.42 | -0.013 | 1.71 | 0 |
| `dip_bump_turn_no` | 109 | 109 | 65/109 (60%) | -1.59 | -1.59 | -0.015 | 2.30 | 0 |
| `fair_value_v4` | 76 | 76 | 43/76 (57%) | -3.34 | -3.34 | -0.044 | 3.34 | 6 |
| `edge_trend_following_inverse` | 238 | 1562 | 89/238 (37%) | -9.55 | -9.55 | -0.006 | 9.87 | 0 |
| `edge_momentum` | 239 | 1611 | 67/239 (28%) | -12.42 | -15.43 | -0.008 | 12.89 | 165 |
| `trend_following_inverse` | 331 | 3339 | 123/331 (37%) | -14.64 | -24.64 | -0.004 | 15.24 | 0 |
| `edge_trend_following` | 222 | 1422 | 48/222 (22%) | -17.53 | -18.55 | -0.012 | 17.53 | 23 |
| `mean_reversion` | 330 | 4788 | 148/330 (45%) | -18.05 | -26.10 | -0.004 | 19.22 | 132 |
| `edge_momentum_inverse` | 287 | 2956 | 115/287 (40%) | -18.16 | -14.19 | -0.006 | 18.55 | 85 |
| `momentum` | 307 | 3062 | 110/307 (36%) | -19.85 | -22.89 | -0.006 | 21.26 | 239 |
| `edge_mean_reversion_inverse` | 259 | 1669 | 78/259 (30%) | -20.18 | -19.20 | -0.012 | 20.83 | 139 |
| `momentum_inverse` | 331 | 5578 | 140/331 (42%) | -26.46 | -35.51 | -0.005 | 27.22 | 128 |
| `mean_reversion_inverse` | 290 | 2501 | 73/290 (25%) | -26.84 | -27.86 | -0.011 | 27.04 | 238 |
| `trend_following` | 325 | 3186 | 77/325 (24%) | -42.52 | -37.61 | -0.013 | 42.52 | 56 |

### Last run (33 markets, `run-20261224-0618.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_no` | 19 | 19 | 9/19 (47%) | +2.70 | +2.69 | +0.142 | 0.69 | 4 |
| `fair_value_v3_no` | 8 | 8 | 6/8 (75%) | +1.70 | +1.69 | +0.212 | 0.52 | 0 |
| `momentum` | 29 | 199 | 16/29 (55%) | +1.15 | +1.14 | +0.006 | 0.61 | 29 |
| `dip_bump` | 20 | 20 | 17/20 (85%) | +1.07 | +1.07 | +0.054 | 0.24 | 0 |
| `fair_value` | 15 | 15 | 7/15 (47%) | +0.88 | +0.86 | +0.059 | 1.30 | 4 |
| `fair_value_v4_no` | 8 | 8 | 6/8 (75%) | +0.77 | +0.77 | +0.096 | 0.52 | 0 |
| `fair_value_v2_no` | 12 | 12 | 5/12 (42%) | +0.38 | +0.38 | +0.032 | 1.00 | 4 |
| `edge_momentum` | 21 | 115 | 9/21 (43%) | +0.09 | +0.09 | +0.001 | 0.63 | 18 |
| `late_lockin` | 1 | 1 | 1/1 (100%) | +0.05 | +0.05 | +0.054 | 0.00 | 1 |
| `fair_value_v3` | 8 | 8 | 4/8 (50%) | +0.01 | +0.01 | +0.001 | 0.85 | 3 |
| `cheap_reversal_no` | 5 | 5 | 0/5 (0%) | -0.30 | -0.30 | -0.060 | 0.30 | 1 |
| `vol_breakout_inverse` | 32 | 71 | 18/32 (56%) | -0.31 | -0.31 | -0.004 | 1.90 | 8 |
| `edge_mean_reversion` | 25 | 196 | 13/25 (52%) | -0.32 | -0.32 | -0.002 | 1.12 | 5 |
| `fair_value_v2` | 8 | 8 | 3/8 (38%) | -0.35 | -0.35 | -0.043 | 0.85 | 5 |
| `cheap_reversal` | 5 | 5 | 0/5 (0%) | -0.56 | -0.56 | -0.113 | 0.56 | 1 |
| `late_lockin_no` | 3 | 3 | 2/3 (67%) | -0.63 | -0.63 | -0.211 | 0.85 | 1 |
| `dip_bump_turn` | 10 | 10 | 5/10 (50%) | -0.72 | -0.72 | -0.072 | 0.79 | 0 |
| `vol_breakout` | 27 | 58 | 13/27 (48%) | -0.90 | -0.91 | -0.015 | 1.38 | 9 |
| `fair_value_v4` | 8 | 8 | 4/8 (50%) | -1.04 | -1.04 | -0.130 | 1.04 | 3 |
| `edge_trend_following` | 20 | 127 | 4/20 (20%) | -1.07 | -1.07 | -0.009 | 1.37 | 1 |
| `dip_bump_turn_no` | 14 | 14 | 6/14 (43%) | -1.26 | -1.26 | -0.090 | 1.44 | 0 |
| `dip_bump_no` | 23 | 23 | 13/23 (57%) | -1.37 | -1.37 | -0.059 | 1.81 | 0 |
| `edge_trend_following_inverse` | 20 | 131 | 5/20 (25%) | -1.79 | -1.79 | -0.014 | 1.82 | 0 |
| `edge_momentum_inverse` | 28 | 252 | 10/28 (36%) | -2.01 | -2.01 | -0.008 | 2.54 | 9 |
| `mean_reversion_inverse` | 27 | 178 | 7/27 (26%) | -2.14 | -2.14 | -0.012 | 2.17 | 27 |
| `edge_mean_reversion_inverse` | 26 | 178 | 8/26 (31%) | -2.18 | -2.18 | -0.012 | 2.67 | 13 |
| `mean_reversion` | 32 | 398 | 14/32 (44%) | -2.56 | -2.56 | -0.006 | 2.56 | 18 |
| `trend_following` | 31 | 299 | 7/31 (23%) | -2.91 | -2.91 | -0.010 | 3.00 | 5 |
| `trend_following_inverse` | 33 | 296 | 10/33 (30%) | -3.65 | -3.65 | -0.012 | 3.94 | 0 |
| `momentum_inverse` | 33 | 483 | 13/33 (39%) | -4.45 | -4.45 | -0.009 | 5.03 | 17 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
