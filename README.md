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

**31 runs, 991 markets observed** (2026-12-20 22:21 UTC to 2027-01-02 01:40 UTC). Paper trading with realistic fills: orders walk the real book, wait out a latency, can miss on price moves or thin books, and cannot fill as a market closes. PnL is per share, no fees.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (300 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (991 markets, 31 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_v2` | 390 | 390 | 201/390 (52%) | +35.94 | -0.63 | +0.092 | 5.44 | 58 |
| `late_lockin` | 91 | 91 | 81/91 (89%) | +35.02 | +0.90 | +0.385 | 0.92 | 26 |
| `fair_value_no` | 518 | 518 | 237/518 (46%) | +33.61 | -5.41 | +0.065 | 4.15 | 146 |
| `fair_value_v2_no` | 402 | 402 | 203/402 (50%) | +33.57 | -6.37 | +0.084 | 3.66 | 66 |
| `late_lockin_no` | 76 | 76 | 65/76 (86%) | +32.94 | +1.12 | +0.433 | 0.95 | 26 |
| `fair_value` | 544 | 544 | 243/544 (45%) | +29.68 | -10.96 | +0.055 | 6.77 | 124 |
| `cheap_reversal_no` | 198 | 198 | 75/198 (38%) | +28.40 | -0.60 | +0.143 | 0.92 | 47 |
| `cheap_reversal` | 204 | 204 | 65/204 (32%) | +26.87 | -8.13 | +0.132 | 1.63 | 47 |
| `fair_value_v3` | 246 | 246 | 159/246 (65%) | +24.81 | +3.29 | +0.101 | 4.26 | 29 |
| `fair_value_v3_no` | 244 | 244 | 156/244 (64%) | +22.67 | -3.22 | +0.093 | 4.04 | 31 |
| `vol_breakout` | 866 | 1820 | 382/866 (44%) | +13.99 | -15.15 | +0.008 | 4.88 | 303 |
| `vol_breakout_inverse` | 964 | 2156 | 500/964 (52%) | +0.47 | -16.65 | +0.000 | 11.73 | 140 |
| `early_stable` | 2 | 2 | 2/2 (100%) | +0.24 | +0.24 | +0.120 | 0.00 | 0 |
| `early_stable_inverse` | 2 | 2 | 0/2 (0%) | -0.28 | -0.28 | -0.140 | 0.28 | 0 |
| `fair_value_v4_no` | 244 | 244 | 143/244 (59%) | -3.96 | -3.96 | -0.016 | 5.88 | 30 |
| `dip_bump_turn_no` | 296 | 296 | 162/296 (55%) | -4.96 | -4.96 | -0.017 | 5.89 | 2 |
| `fair_value_v4` | 246 | 246 | 147/246 (60%) | -5.90 | -5.90 | -0.024 | 7.31 | 27 |
| `dip_bump_turn` | 293 | 293 | 175/293 (60%) | -6.31 | -6.31 | -0.021 | 6.60 | 1 |
| `dip_bump` | 657 | 657 | 452/657 (69%) | -9.17 | -9.17 | -0.014 | 10.02 | 7 |
| `dip_bump_no` | 667 | 667 | 451/667 (68%) | -13.92 | -13.92 | -0.021 | 15.21 | 7 |
| `edge_mean_reversion` | 823 | 7398 | 354/823 (43%) | -19.49 | -59.49 | -0.003 | 24.78 | 84 |
| `edge_momentum` | 727 | 4700 | 222/727 (31%) | -27.66 | -35.67 | -0.006 | 27.92 | 501 |
| `edge_trend_following_inverse` | 716 | 4235 | 255/716 (36%) | -32.49 | -33.49 | -0.008 | 32.79 | 0 |
| `edge_trend_following` | 682 | 4096 | 184/682 (27%) | -42.20 | -42.25 | -0.010 | 42.47 | 68 |
| `edge_mean_reversion_inverse` | 775 | 5046 | 249/775 (32%) | -44.42 | -44.45 | -0.009 | 44.97 | 465 |
| `trend_following_inverse` | 982 | 9484 | 335/982 (34%) | -46.90 | -78.90 | -0.005 | 47.21 | 0 |
| `mean_reversion_inverse` | 879 | 7279 | 253/879 (29%) | -56.31 | -67.07 | -0.008 | 57.09 | 782 |
| `momentum` | 900 | 8572 | 304/900 (34%) | -59.70 | -66.75 | -0.007 | 59.97 | 758 |
| `edge_momentum_inverse` | 858 | 8365 | 353/858 (41%) | -64.46 | -63.49 | -0.008 | 64.69 | 268 |
| `momentum_inverse` | 991 | 16124 | 421/991 (42%) | -77.87 | -121.63 | -0.005 | 78.06 | 435 |
| `mean_reversion` | 981 | 14067 | 411/981 (42%) | -82.88 | -114.93 | -0.006 | 83.09 | 458 |
| `trend_following` | 972 | 9414 | 240/972 (25%) | -116.40 | -96.55 | -0.012 | 116.76 | 153 |

### Last run (33 markets, `run-20270101-1958.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown | missed fills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fair_value_no` | 13 | 13 | 9/13 (69%) | +3.85 | +3.83 | +0.296 | 0.59 | 6 |
| `late_lockin` | 5 | 5 | 4/5 (80%) | +2.75 | +0.75 | +0.550 | 0.15 | 1 |
| `fair_value_v3` | 6 | 6 | 5/6 (83%) | +1.84 | +1.83 | +0.307 | 0.43 | 0 |
| `fair_value_v2` | 14 | 14 | 7/14 (50%) | +1.83 | +0.83 | +0.131 | 1.69 | 1 |
| `fair_value_v2_no` | 8 | 8 | 5/8 (62%) | +1.78 | +1.77 | +0.223 | 0.64 | 3 |
| `vol_breakout` | 28 | 62 | 11/28 (39%) | +1.68 | +0.68 | +0.027 | 0.95 | 7 |
| `cheap_reversal_no` | 4 | 4 | 3/4 (75%) | +1.38 | +1.38 | +0.346 | 0.00 | 2 |
| `fair_value` | 23 | 23 | 8/23 (35%) | +1.36 | +0.36 | +0.059 | 1.30 | 5 |
| `late_lockin_no` | 3 | 3 | 3/3 (100%) | +1.10 | +0.10 | +0.367 | 0.00 | 1 |
| `fair_value_v4` | 6 | 6 | 5/6 (83%) | +0.69 | +0.69 | +0.115 | 0.43 | 0 |
| `cheap_reversal` | 7 | 7 | 1/7 (14%) | +0.64 | -0.36 | +0.091 | 0.36 | 3 |
| `fair_value_v3_no` | 5 | 5 | 3/5 (60%) | +0.36 | +1.36 | +0.072 | 0.55 | 2 |
| `fair_value_v4_no` | 5 | 5 | 3/5 (60%) | +0.07 | +0.07 | +0.014 | 0.18 | 2 |
| `dip_bump_turn_no` | 9 | 9 | 4/9 (44%) | -0.10 | -0.10 | -0.011 | 0.33 | 0 |
| `edge_mean_reversion_inverse` | 27 | 202 | 14/27 (52%) | -0.16 | -0.16 | -0.001 | 0.74 | 20 |
| `dip_bump_turn` | 9 | 9 | 4/9 (44%) | -0.43 | -0.43 | -0.047 | 0.61 | 0 |
| `mean_reversion_inverse` | 27 | 169 | 11/27 (41%) | -0.43 | -0.43 | -0.003 | 1.36 | 32 |
| `dip_bump_no` | 19 | 19 | 12/19 (63%) | -0.54 | -0.54 | -0.028 | 0.84 | 0 |
| `edge_trend_following` | 22 | 164 | 5/22 (23%) | -0.62 | -0.62 | -0.004 | 0.89 | 2 |
| `dip_bump` | 23 | 23 | 12/23 (52%) | -1.48 | -1.48 | -0.064 | 1.58 | 1 |
| `edge_momentum` | 28 | 244 | 7/28 (25%) | -1.52 | -1.52 | -0.006 | 1.78 | 15 |
| `edge_mean_reversion` | 29 | 279 | 9/29 (31%) | -1.79 | -2.79 | -0.006 | 2.19 | 4 |
| `edge_trend_following_inverse` | 24 | 147 | 3/24 (12%) | -2.29 | -2.29 | -0.016 | 2.29 | 0 |
| `trend_following_inverse` | 31 | 317 | 9/31 (29%) | -2.40 | -3.40 | -0.008 | 2.40 | 0 |
| `trend_following` | 32 | 338 | 5/32 (16%) | -3.09 | -3.09 | -0.009 | 3.45 | 5 |
| `vol_breakout_inverse` | 32 | 66 | 17/32 (53%) | -3.20 | -2.21 | -0.049 | 4.50 | 4 |
| `momentum_inverse` | 33 | 590 | 10/33 (30%) | -3.77 | -4.77 | -0.006 | 3.77 | 21 |
| `edge_momentum_inverse` | 29 | 319 | 9/29 (31%) | -3.95 | -3.95 | -0.012 | 3.99 | 12 |
| `momentum` | 29 | 323 | 5/29 (17%) | -4.31 | -4.31 | -0.013 | 4.31 | 23 |
| `mean_reversion` | 33 | 499 | 9/33 (27%) | -6.03 | -8.03 | -0.012 | 6.24 | 10 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
