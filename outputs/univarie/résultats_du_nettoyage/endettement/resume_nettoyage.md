# Nettoyage de `endettement`

- **Action appliquée** : Remplacement des valeurs hors [-1, 1] par tirage aléatoire suivant la loi valide
- **Valeurs modifiées** : 217 / 108,576
- **Justification** : Le ratio capitaux propres / total bilan peut être négatif (pertes accumulées), mais doit rester compris entre -1 et 1. Les valeurs hors [-1, 1] sont remplacées par tirage sur la distribution valide [-1, 1] afin de préserver les autres colonnes.

## Statistiques avant / après
- **Avant** : min=-20.12, médiane=0.3654, max=1.183, NA=0
- **Après** : min=-0.9898, médiane=0.3651, max=1, NA=0
