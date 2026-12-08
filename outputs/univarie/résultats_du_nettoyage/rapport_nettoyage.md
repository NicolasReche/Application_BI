# Rapport global de nettoyage

- **Source** : `..\DATA\base_prospect.csv` (108,521 lignes, 19 colonnes)
- **Sortie nettoyée** : `..\DATA\cleaned\base_prospect_nettoyee.csv`
- **Variables nettoyées** : 8

## Variables nettoyées
- `ca_export_FK` : 6477 NA imputés par tirage aléatoire empirique.
- `risque` : 936 NA imputés par tirage aléatoire empirique.
- `endettement` : 217 valeurs hors [-1, 1] remplacées par tirage aléatoire.
- `evo_risque` : 1538 NA imputés par tirage aléatoire empirique.
- `type_com` : 1079 NA imputés par tirage aléatoire empirique.
- `chgt_dir` : 35766 NA isolés en `'Non renseigné'`.
- `ca_export_FK_manquant` : colonne ajoutée (6477 lignes à 1).
- Doublons exacts : 55 lignes supprimées (repérées sur les données brutes).

## Variables conservées sans modification
- `code_cr` : conservée telle quelle (**Aucun nettoyage requis** : variable complète (0 `NA`) et sans anomalie de domaine....)
- `dept` : conservée telle quelle (**Aucun nettoyage requis** : variable complète (0 `NA`) et sans anomalie de domaine....)
- `effectif` : conservée telle quelle (**Ne pas supprimer les 3,009 valeurs extrêmes** : `effectif` suit une **loi de puissance** (queue lo...)
- `ca_total_FL` : conservée telle quelle (**Ne pas supprimer les 2,520 valeurs extrêmes** : `ca_total_FL` suit une **loi de puissance** (queue...)
- `evo_benefice` : conservée telle quelle (**Ne pas supprimer les 8,964 valeurs extrêmes** : `evo_benefice` suit une **loi de puissance** (queu...)
- `ratio_benef` : conservée telle quelle (**Ne pas supprimer les 3,060 valeurs extrêmes** : `ratio_benef` suit une **loi de puissance** (queue...)
- `evo_effectif` : conservée telle quelle (**Ne pas supprimer les 7,341 valeurs extrêmes** : `evo_effectif` suit une **loi de puissance** (queu...)
- `age` : conservée telle quelle (**Nettoyage modéré** : `age` ne suit pas une loi de puissance. Aucune erreur métier détectée ; les 1...)
- `activite` : conservée telle quelle (**Aucun nettoyage requis** : variable complète (0 `NA`) et sans anomalie de domaine....)
- `actionnaire` : conservée telle quelle (**Aucun nettoyage requis** : variable complète (0 `NA`) et sans anomalie de domaine....)
- `forme_jur_simpl` : conservée telle quelle (**Regroupement optionnel** : aucune erreur ni valeur manquante. Seules 3 modalités très rares (< 0,1...)
- `rdv` : conservée telle quelle (**Aucun nettoyage requis** : variable complète (0 `NA`) et sans anomalie de domaine....)
