# Tyche

Prototype de recherche et de backtesting de stratégies sur les marchés Bitcoin et Polymarket. **Aucun ordre réel n'est envoyé.**

## Objectif
Comparer six approches : latence, retour à la moyenne, momentum, modèle probabiliste, déséquilibre du carnet et apprentissage automatique.

## Architecture
- `tyche/data.py` : normalisation des observations Bitcoin et Polymarket.
- `tyche/strategies.py` : signaux des six stratégies, avec implémentations exploratoires ou interfaces explicites.
- `tyche/backtest.py` : simulation sans look-ahead, frais configurables.
- `tests/` : tests automatisés ; `.github/workflows/ci.yml` : CI.

## Démarrage
```bash
python -m pip install -e ".[dev]"
pytest
```

Les flux temps réel, l'archivage Parquet et les modèles entraînés sont des étapes ultérieures. Les probabilités Polymarket ne constituent pas à elles seules un signal profitable : il faut prendre en compte liquidité, spread, frais, latence et résolution des marchés.
