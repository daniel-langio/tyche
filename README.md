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

**1 runs, 1 markets observed** (2026-12-20 22:21 UTC to 2026-12-20 22:45 UTC). Paper trading: one share per trade, no fees, fills at the next quote.

- **Data frequency:** target 1 sample per second (one Polymarket order-book snapshot and one BTC price per sample); measured 1 samples per second (300 samples per 5-minute market).
- **Decision frequency:** every strategy is evaluated on every new sample; a signal fills at the next sample, so roughly every second.
- Win rate is winning markets / markets the arm traded in. PnL is per share in USD; trades settled by the BTC proxy (outcome not yet published) are counted in `stats.json`.

### All time (1 markets, 1 runs)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown |
|---|---:|---:|---:|---:|---:|---:|---:|
| `vol_breakout_inverse` | 1 | 1 | 1/1 (100%) | +0.34 | +0.34 | +0.340 | 0.00 |
| `edge_momentum_inverse` | 1 | 6 | 1/1 (100%) | +0.23 | +0.23 | +0.038 | 0.00 |
| `edge_mean_reversion_inverse` | 1 | 6 | 1/1 (100%) | +0.20 | +0.20 | +0.033 | 0.00 |
| `mean_reversion_inverse` | 1 | 9 | 1/1 (100%) | +0.20 | +0.20 | +0.022 | 0.00 |
| `momentum_inverse` | 1 | 12 | 1/1 (100%) | +0.19 | +0.18 | +0.015 | 0.00 |
| `dip_bump` | 1 | 1 | 1/1 (100%) | +0.08 | +0.08 | +0.080 | 0.00 |
| `dip_bump_no` | 1 | 1 | 1/1 (100%) | +0.08 | +0.08 | +0.080 | 0.00 |
| `trend_following` | 1 | 7 | 0/1 (0%) | -0.01 | -0.01 | -0.001 | 0.01 |
| `edge_trend_following_inverse` | 1 | 6 | 0/1 (0%) | -0.02 | -0.02 | -0.003 | 0.02 |
| `edge_trend_following` | 1 | 6 | 0/1 (0%) | -0.10 | -0.10 | -0.017 | 0.10 |
| `trend_following_inverse` | 1 | 7 | 0/1 (0%) | -0.13 | -0.13 | -0.019 | 0.13 |
| `edge_mean_reversion` | 1 | 6 | 0/1 (0%) | -0.31 | -0.31 | -0.052 | 0.31 |
| `mean_reversion` | 1 | 9 | 0/1 (0%) | -0.31 | -0.31 | -0.035 | 0.31 |
| `momentum` | 1 | 12 | 0/1 (0%) | -0.34 | -0.34 | -0.028 | 0.34 |
| `edge_momentum` | 1 | 6 | 0/1 (0%) | -0.35 | -0.35 | -0.058 | 0.35 |
| `vol_breakout` | 1 | 1 | 0/1 (0%) | -0.36 | -0.36 | -0.360 | 0.36 |
| `fair_value_v2` | 1 | 1 | 0/1 (0%) | -0.56 | -0.56 | -0.560 | 0.56 |
| `fair_value_v3` | 1 | 1 | 0/1 (0%) | -0.56 | -0.56 | -0.560 | 0.56 |
| `fair_value_v4` | 1 | 1 | 0/1 (0%) | -0.56 | -0.56 | -0.560 | 0.56 |
| `fair_value` | 1 | 1 | 0/1 (0%) | -0.61 | -0.61 | -0.610 | 0.61 |

### Last run (1 markets, `run-20261220-2221.jsonl`)

| arm | markets played | trades | win rate | PnL | PnL (mark-to-market) | PnL / trade | max drawdown |
|---|---:|---:|---:|---:|---:|---:|---:|
| `vol_breakout_inverse` | 1 | 1 | 1/1 (100%) | +0.34 | +0.34 | +0.340 | 0.00 |
| `edge_momentum_inverse` | 1 | 6 | 1/1 (100%) | +0.23 | +0.23 | +0.038 | 0.00 |
| `edge_mean_reversion_inverse` | 1 | 6 | 1/1 (100%) | +0.20 | +0.20 | +0.033 | 0.00 |
| `mean_reversion_inverse` | 1 | 9 | 1/1 (100%) | +0.20 | +0.20 | +0.022 | 0.00 |
| `momentum_inverse` | 1 | 12 | 1/1 (100%) | +0.19 | +0.18 | +0.015 | 0.00 |
| `dip_bump` | 1 | 1 | 1/1 (100%) | +0.08 | +0.08 | +0.080 | 0.00 |
| `dip_bump_no` | 1 | 1 | 1/1 (100%) | +0.08 | +0.08 | +0.080 | 0.00 |
| `trend_following` | 1 | 7 | 0/1 (0%) | -0.01 | -0.01 | -0.001 | 0.01 |
| `edge_trend_following_inverse` | 1 | 6 | 0/1 (0%) | -0.02 | -0.02 | -0.003 | 0.02 |
| `edge_trend_following` | 1 | 6 | 0/1 (0%) | -0.10 | -0.10 | -0.017 | 0.10 |
| `trend_following_inverse` | 1 | 7 | 0/1 (0%) | -0.13 | -0.13 | -0.019 | 0.13 |
| `edge_mean_reversion` | 1 | 6 | 0/1 (0%) | -0.31 | -0.31 | -0.052 | 0.31 |
| `mean_reversion` | 1 | 9 | 0/1 (0%) | -0.31 | -0.31 | -0.035 | 0.31 |
| `momentum` | 1 | 12 | 0/1 (0%) | -0.34 | -0.34 | -0.028 | 0.34 |
| `edge_momentum` | 1 | 6 | 0/1 (0%) | -0.35 | -0.35 | -0.058 | 0.35 |
| `vol_breakout` | 1 | 1 | 0/1 (0%) | -0.36 | -0.36 | -0.360 | 0.36 |
| `fair_value_v2` | 1 | 1 | 0/1 (0%) | -0.56 | -0.56 | -0.560 | 0.56 |
| `fair_value_v3` | 1 | 1 | 0/1 (0%) | -0.56 | -0.56 | -0.560 | 0.56 |
| `fair_value_v4` | 1 | 1 | 0/1 (0%) | -0.56 | -0.56 | -0.560 | 0.56 |
| `fair_value` | 1 | 1 | 0/1 (0%) | -0.61 | -0.61 | -0.610 | 0.61 |

Raw numbers: [`live_run/stats.json`](live_run/stats.json), runs in `live_run/runs/`.
<!-- LIVE_STATS_END -->

## Reading CI results

`python -m tyche.tools.ci_logs summary <run_id>` prints every strategy summary of a workflow run;
`trades` and `examples` export the trade rows and example markets the analysis workflows print.
It cleans the logs and restores the JSON braces GitHub masks (`tyche/tools/ci_logs.py`).
