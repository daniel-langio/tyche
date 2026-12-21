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

**2 runs, 34 markets observed** (2026-12-20 22:21 UTC to 2026-12-21 09:35 UTC). Paper trading: one share per trade, no fees, fills at the next quote.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (300 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (34 markets, 2 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown |
|---|---:|---:|---:|---:|---:|---:|---:|
| `late_lockin` | 4 | 4 | 4/4 (100%) | +2.75 | -0.26 | +0.688 | 0.00 |
| `fair_value_v2` | 14 | 14 | 7/14 (50%) | +1.71 | -1.30 | +0.122 | 1.10 |
| `cheap_reversal` | 11 | 11 | 5/11 (45%) | +1.57 | -0.43 | +0.143 | 0.52 |
| `fair_value` | 22 | 22 | 11/22 (50%) | +1.52 | -0.50 | +0.069 | 2.26 |
| `fair_value_v3` | 8 | 8 | 5/8 (62%) | +1.02 | -0.99 | +0.128 | 1.10 |
| `vol_breakout_inverse` | 34 | 91 | 19/34 (56%) | +0.44 | +2.42 | +0.005 | 1.76 |
| `dip_bump_turn_no` | 13 | 13 | 9/13 (69%) | +0.35 | +0.35 | +0.027 | 0.20 |
| `dip_bump` | 26 | 26 | 20/26 (77%) | +0.19 | +0.19 | +0.007 | 0.60 |
| `dip_bump_turn` | 12 | 12 | 7/12 (58%) | -0.03 | -0.03 | -0.003 | 0.30 |
| `cheap_reversal_no` | 5 | 5 | 2/5 (40%) | -0.05 | -0.05 | -0.010 | 0.31 |
| `fair_value_v2_no` | 11 | 11 | 5/11 (45%) | -0.15 | -1.15 | -0.014 | 1.66 |
| `fair_value_v3_no` | 8 | 8 | 4/8 (50%) | -0.22 | -1.22 | -0.028 | 1.39 |
| `trend_following_inverse` | 34 | 324 | 13/34 (38%) | -0.25 | -2.25 | -0.001 | 2.03 |
| `fair_value_v4_no` | 8 | 8 | 4/8 (50%) | -0.44 | -0.44 | -0.055 | 0.99 |
| `dip_bump_no` | 22 | 22 | 15/22 (68%) | -0.48 | -0.48 | -0.022 | 1.02 |
| `edge_trend_following_inverse` | 23 | 117 | 8/23 (35%) | -0.61 | -0.61 | -0.005 | 0.92 |
| `edge_mean_reversion` | 30 | 292 | 11/30 (37%) | -0.88 | -1.88 | -0.003 | 2.30 |
| `fair_value_v4` | 8 | 8 | 3/8 (38%) | -1.12 | -1.12 | -0.140 | 1.58 |
| `edge_trend_following` | 23 | 117 | 6/23 (26%) | -1.65 | -1.66 | -0.014 | 1.91 |
| `vol_breakout` | 34 | 91 | 13/34 (38%) | -1.83 | -3.85 | -0.020 | 3.54 |
| `edge_momentum` | 32 | 330 | 10/32 (31%) | -1.88 | -3.89 | -0.006 | 2.54 |
| `fair_value_no` | 21 | 21 | 7/21 (33%) | -2.03 | -4.03 | -0.097 | 3.50 |
| `edge_momentum_inverse` | 32 | 330 | 8/32 (25%) | -3.69 | -1.69 | -0.011 | 3.92 |
| `momentum` | 34 | 681 | 13/34 (38%) | -3.79 | -5.81 | -0.006 | 4.80 |
| `edge_mean_reversion_inverse` | 30 | 292 | 12/30 (40%) | -4.04 | -3.05 | -0.014 | 4.49 |
| `mean_reversion_inverse` | 34 | 614 | 12/34 (35%) | -4.62 | -5.64 | -0.007 | 4.85 |
| `mean_reversion` | 34 | 614 | 11/34 (32%) | -5.12 | -4.13 | -0.008 | 5.13 |
| `trend_following` | 34 | 324 | 9/34 (26%) | -5.96 | -3.98 | -0.018 | 6.33 |
| `momentum_inverse` | 34 | 681 | 10/34 (29%) | -7.13 | -5.15 | -0.011 | 7.32 |

### Last run (33 markets, `run-20261221-0352.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown |
|---|---:|---:|---:|---:|---:|---:|---:|
| `late_lockin` | 4 | 4 | 4/4 (100%) | +2.75 | -0.26 | +0.688 | 0.00 |
| `fair_value_v2` | 13 | 13 | 7/13 (54%) | +2.27 | -0.74 | +0.175 | 0.54 |
| `fair_value` | 21 | 21 | 11/21 (52%) | +2.13 | +0.11 | +0.101 | 2.26 |
| `fair_value_v3` | 7 | 7 | 5/7 (71%) | +1.58 | -0.43 | +0.226 | 0.54 |
| `cheap_reversal` | 11 | 11 | 5/11 (45%) | +1.57 | -0.43 | +0.143 | 0.52 |
| `dip_bump_turn_no` | 13 | 13 | 9/13 (69%) | +0.35 | +0.35 | +0.027 | 0.20 |
| `dip_bump` | 25 | 25 | 19/25 (76%) | +0.11 | +0.11 | +0.004 | 0.60 |
| `vol_breakout_inverse` | 33 | 90 | 18/33 (55%) | +0.10 | +2.08 | +0.001 | 1.76 |
| `dip_bump_turn` | 12 | 12 | 7/12 (58%) | -0.03 | -0.03 | -0.003 | 0.30 |
| `cheap_reversal_no` | 5 | 5 | 2/5 (40%) | -0.05 | -0.05 | -0.010 | 0.31 |
| `trend_following_inverse` | 33 | 317 | 13/33 (39%) | -0.12 | -2.12 | -0.000 | 1.90 |
| `fair_value_v2_no` | 11 | 11 | 5/11 (45%) | -0.15 | -1.15 | -0.014 | 1.66 |
| `fair_value_v3_no` | 8 | 8 | 4/8 (50%) | -0.22 | -1.22 | -0.028 | 1.39 |
| `fair_value_v4_no` | 8 | 8 | 4/8 (50%) | -0.44 | -0.44 | -0.055 | 0.99 |
| `dip_bump_no` | 21 | 21 | 14/21 (67%) | -0.56 | -0.56 | -0.027 | 1.02 |
| `fair_value_v4` | 7 | 7 | 3/7 (43%) | -0.56 | -0.56 | -0.080 | 1.02 |
| `edge_mean_reversion` | 29 | 286 | 11/29 (38%) | -0.56 | -1.56 | -0.002 | 2.17 |
| `edge_trend_following_inverse` | 22 | 111 | 8/22 (36%) | -0.59 | -0.59 | -0.005 | 0.92 |
| `vol_breakout` | 33 | 90 | 13/33 (39%) | -1.47 | -3.49 | -0.016 | 3.54 |
| `edge_momentum` | 31 | 324 | 10/31 (32%) | -1.53 | -3.54 | -0.005 | 2.21 |
| `edge_trend_following` | 22 | 111 | 6/22 (27%) | -1.55 | -1.56 | -0.014 | 1.81 |
| `fair_value_no` | 21 | 21 | 7/21 (33%) | -2.03 | -4.03 | -0.097 | 3.50 |
| `momentum` | 33 | 669 | 13/33 (39%) | -3.46 | -5.47 | -0.005 | 4.80 |
| `edge_momentum_inverse` | 31 | 324 | 7/31 (23%) | -3.92 | -1.92 | -0.012 | 3.92 |
| `edge_mean_reversion_inverse` | 29 | 286 | 11/29 (38%) | -4.24 | -3.25 | -0.015 | 4.49 |
| `mean_reversion` | 33 | 605 | 11/33 (33%) | -4.81 | -3.82 | -0.008 | 5.10 |
| `mean_reversion_inverse` | 33 | 605 | 11/33 (33%) | -4.82 | -5.84 | -0.008 | 4.85 |
| `trend_following` | 33 | 317 | 9/33 (27%) | -5.95 | -3.97 | -0.019 | 6.32 |
| `momentum_inverse` | 33 | 669 | 9/33 (27%) | -7.32 | -5.34 | -0.011 | 7.32 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
