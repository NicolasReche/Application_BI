# Nettoyage de `ca_export_FK`

- **Action appliquée** : Imputation des NA par tirage aléatoire selon la loi empirique des valeurs valides
- **Valeurs modifiées** : 6,477 / 108,521
- **Justification** : Remplacement des 6,477 valeurs manquantes (5.97 %) par tirage parmi les valeurs observées comprises entre 0 et le CA total, sans dépasser le CA total de la ligne. Limite : le manque n'est pas réparti au hasard (63 % des manques sont des affaires personnelles) ; la colonne ca_export_FK_manquant en garde la trace.

## Statistiques avant / après
- **Avant** : min=-8581, médiane=1, max=8.11e+05, NA=6477
- **Après** : min=-8581, médiane=1, max=8.11e+05, NA=0
