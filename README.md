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

**8 runs, 232 markets observed** (2026-12-20 22:21 UTC to 2026-12-23 11:55 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (299.9 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (232 markets, 8 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 92 | 92 | 55/92 (60%) | +16.18 | +4.10 | +0.176 | 2.14 | 9 |
| `late_lockin` | 30 | 30 | 28/30 (93%) | +10.62 | -0.44 | +0.354 | 0.92 | 2 |
| `fair_value` | 128 | 128 | 64/128 (50%) | +9.68 | -0.42 | +0.076 | 2.96 | 23 |
| `late_lockin_no` | 17 | 17 | 15/17 (88%) | +8.91 | +0.89 | +0.524 | 0.00 | 5 |
| `fair_value_v3` | 54 | 54 | 38/54 (70%) | +8.70 | +2.63 | +0.161 | 1.11 | 2 |
| `fair_value_v2_no` | 75 | 75 | 40/75 (53%) | +7.41 | -2.65 | +0.099 | 1.85 | 12 |
| `cheap_reversal_no` | 41 | 41 | 19/41 (46%) | +6.32 | +1.32 | +0.154 | 0.32 | 8 |
| `fair_value_no` | 108 | 108 | 46/108 (43%) | +2.51 | -9.56 | +0.023 | 3.50 | 35 |
| `cheap_reversal` | 55 | 55 | 14/55 (25%) | +2.17 | -3.83 | +0.039 | 1.62 | 8 |
| `vol_breakout_inverse` | 228 | 573 | 118/228 (52%) | +1.37 | -0.67 | +0.002 | 6.15 | 24 |
| `fair_value_v3_no` | 42 | 42 | 24/42 (57%) | +1.02 | -6.01 | +0.024 | 1.39 | 7 |
| `dip_bump_no` | 156 | 156 | 114/156 (73%) | +0.49 | +0.49 | +0.003 | 2.51 | 2 |
| `dip_bump_turn_no` | 78 | 78 | 49/78 (63%) | +0.37 | +0.37 | +0.005 | 1.27 | 0 |
| `dip_bump_turn` | 77 | 77 | 47/77 (61%) | -0.41 | -0.41 | -0.005 | 1.35 | 0 |
| `dip_bump` | 161 | 161 | 114/161 (71%) | -1.24 | -1.24 | -0.008 | 2.25 | 1 |
| `edge_mean_reversion` | 197 | 1815 | 86/197 (44%) | -1.44 | -9.44 | -0.001 | 4.07 | 13 |
| `fair_value_v4` | 54 | 54 | 32/54 (59%) | -2.12 | -2.12 | -0.039 | 3.27 | 2 |
| `vol_breakout` | 214 | 506 | 90/214 (42%) | -2.19 | -8.27 | -0.004 | 4.88 | 54 |
| `fair_value_v4_no` | 42 | 42 | 21/42 (50%) | -2.86 | -2.86 | -0.068 | 3.11 | 7 |
| `edge_trend_following_inverse` | 174 | 1168 | 60/174 (34%) | -8.36 | -8.36 | -0.007 | 8.89 | 0 |
| `trend_following_inverse` | 232 | 2402 | 82/232 (35%) | -9.14 | -18.14 | -0.004 | 10.29 | 0 |
| `edge_momentum` | 172 | 1260 | 48/172 (28%) | -9.91 | -12.92 | -0.008 | 10.28 | 112 |
| `edge_trend_following` | 161 | 1054 | 36/161 (22%) | -13.10 | -13.12 | -0.012 | 13.10 | 19 |
| `edge_mean_reversion_inverse` | 188 | 1240 | 60/188 (32%) | -13.22 | -12.23 | -0.011 | 13.55 | 93 |
| `edge_momentum_inverse` | 207 | 2194 | 77/207 (37%) | -14.76 | -12.78 | -0.007 | 15.24 | 54 |
| `mean_reversion` | 232 | 3457 | 103/232 (44%) | -16.32 | -20.35 | -0.005 | 17.95 | 82 |
| `momentum` | 220 | 2427 | 75/220 (34%) | -17.71 | -20.76 | -0.007 | 18.10 | 151 |
| `mean_reversion_inverse` | 209 | 1956 | 59/209 (28%) | -19.02 | -20.04 | -0.010 | 19.44 | 153 |
| `momentum_inverse` | 232 | 4050 | 94/232 (41%) | -20.11 | -28.16 | -0.005 | 20.90 | 79 |
| `trend_following` | 229 | 2273 | 53/229 (23%) | -32.30 | -27.38 | -0.014 | 32.30 | 42 |

### Last run (33 markets, `run-20261223-0612.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `cheap_reversal_no` | 5 | 5 | 3/5 (60%) | +1.20 | +0.20 | +0.240 | 0.09 | 1 |
| `late_lockin` | 2 | 2 | 2/2 (100%) | +1.05 | +0.05 | +0.524 | 0.00 | 0 |
| `late_lockin_no` | 1 | 1 | 1/1 (100%) | +1.00 | -0.00 | +0.999 | 0.00 | 1 |
| `fair_value_v2` | 16 | 16 | 7/16 (44%) | +0.65 | -0.36 | +0.041 | 2.14 | 2 |
| `fair_value_v3` | 6 | 6 | 4/6 (67%) | +0.55 | -0.45 | +0.092 | 1.11 | 0 |
| `fair_value` | 16 | 16 | 7/16 (44%) | +0.32 | -0.69 | +0.020 | 1.76 | 5 |
| `dip_bump_turn_no` | 5 | 5 | 4/5 (80%) | +0.31 | +0.31 | +0.062 | 0.06 | 0 |
| `fair_value_v3_no` | 7 | 7 | 4/7 (57%) | +0.17 | -0.83 | +0.024 | 1.03 | 3 |
| `dip_bump` | 22 | 22 | 16/22 (73%) | +0.05 | +0.05 | +0.002 | 0.95 | 0 |
| `fair_value_v4` | 6 | 6 | 4/6 (67%) | -0.05 | -0.05 | -0.008 | 0.78 | 0 |
| `dip_bump_turn` | 15 | 15 | 8/15 (53%) | -0.31 | -0.31 | -0.021 | 0.53 | 0 |
| `fair_value_v2_no` | 8 | 8 | 3/8 (38%) | -0.36 | -0.36 | -0.045 | 1.73 | 6 |
| `cheap_reversal` | 9 | 9 | 1/9 (11%) | -0.45 | -1.45 | -0.050 | 1.30 | 1 |
| `edge_mean_reversion` | 28 | 247 | 11/28 (39%) | -0.47 | -1.47 | -0.002 | 2.58 | 0 |
| `dip_bump_no` | 20 | 20 | 12/20 (60%) | -0.66 | -0.66 | -0.033 | 0.76 | 0 |
| `vol_breakout` | 30 | 59 | 11/30 (37%) | -0.74 | -1.74 | -0.013 | 1.74 | 13 |
| `vol_breakout_inverse` | 32 | 79 | 17/32 (53%) | -0.81 | -0.81 | -0.010 | 1.37 | 4 |
| `mean_reversion` | 33 | 460 | 13/33 (39%) | -0.86 | -0.86 | -0.002 | 3.68 | 16 |
| `edge_momentum` | 21 | 114 | 7/21 (33%) | -0.86 | -0.86 | -0.008 | 1.28 | 22 |
| `edge_mean_reversion_inverse` | 25 | 107 | 7/25 (28%) | -1.01 | -1.01 | -0.009 | 1.08 | 19 |
| `momentum` | 32 | 205 | 13/32 (41%) | -1.03 | -1.03 | -0.005 | 1.34 | 29 |
| `edge_trend_following` | 22 | 126 | 7/22 (32%) | -1.05 | -1.05 | -0.008 | 1.13 | 2 |
| `edge_trend_following_inverse` | 26 | 146 | 6/26 (23%) | -1.35 | -1.35 | -0.009 | 1.58 | 0 |
| `mean_reversion_inverse` | 27 | 106 | 4/27 (15%) | -1.36 | -1.36 | -0.013 | 1.63 | 33 |
| `edge_momentum_inverse` | 28 | 270 | 11/28 (39%) | -1.57 | -1.57 | -0.006 | 1.83 | 9 |
| `fair_value_no` | 14 | 14 | 3/14 (21%) | -1.84 | -1.84 | -0.132 | 2.23 | 7 |
| `fair_value_v4_no` | 7 | 7 | 2/7 (29%) | -1.95 | -1.95 | -0.279 | 1.95 | 3 |
| `trend_following_inverse` | 33 | 321 | 13/33 (39%) | -2.04 | -2.04 | -0.006 | 2.87 | 0 |
| `momentum_inverse` | 33 | 503 | 15/33 (45%) | -2.42 | -3.42 | -0.005 | 3.03 | 15 |
| `trend_following` | 32 | 302 | 9/32 (28%) | -3.81 | -3.82 | -0.013 | 4.28 | 4 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
