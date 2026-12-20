# Tyche

Prototype de recherche et de backtesting de stratégies sur les marchés Bitcoin et Polymarket. **Aucun ordre réel n'est envoyé.**

## Objectif
Comparer six approches : latence, retour à la moyenne, momentum, modèle probabiliste, déséquilibre du carnet et apprentissage automatique.

## Architecture
- `tyche/data/` : observations Bitcoin et Polymarket normalisées.
- `tyche/strategies/` : six stratégies, chacune dans son propre fichier Python.
- `tyche/backtests/` : moteur de simulation sans look-ahead et frais configurables.
- `tests/` : tests automatisés ; `.github/workflows/ci.yml` : CI.

## Démarrage
```bash
python -m pip install -e ".[dev]"
pytest
```

Les flux temps réel, l'archivage Parquet et les modèles entraînés sont des étapes ultérieures. Les probabilités Polymarket ne constituent pas à elles seules un signal profitable : il faut prendre en compte liquidité, spread, frais, latence et résolution des marchés.
