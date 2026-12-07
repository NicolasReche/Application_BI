# Nettoyage de `chgt_dir`

- **Action appliquée** : Encodage des NA en 3ème modalité 'Non renseigné'
- **Valeurs modifiées** : 35,766 / 108,576
- **Justification** : Manque fortement structuré (MAR, 35,766 NA soit 32.9 %) : isoler les valeurs manquantes dans une 3ème catégorie 'Non renseigné' préserve l'information sans supprimer de lignes ni biaiser les modalités '0' et '1'.

## Modalités avant / après
- **Avant** : 2 modalités, NA=35766
- **Après** : 3 modalités, NA=0
