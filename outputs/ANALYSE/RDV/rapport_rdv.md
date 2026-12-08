# Analyse globale des rendez-vous (`rdv`)

- **Base** : `base_prospect_nettoyee.csv` (108,576 prospects)
- **Rendez-vous obtenus** : 11,213 (**10.33 %**)

## Variables les plus discriminantes (V de Cramér)

- `dept` (spatial (département)) : V de Cramér = `0.0963`, taux de `5.81 %` à `34.94 %`
- `forme_jur_simpl` (catégorielle) : V de Cramér = `0.0903`, taux de `5.66 %` à `28.72 %`
- `ca_total_FL` (numérique) : V de Cramér = `0.0852`, taux de `5.62 %` à `14.09 %`
- `effectif` (numérique) : V de Cramér = `0.0813`, taux de `5.95 %` à `13.69 %`
- `actionnaire` (catégorielle) : V de Cramér = `0.0742`, taux de `7.1 %` à `11.98 %`
- `ca_export_FK` (numérique) : V de Cramér = `0.0592`, taux de `6.64 %` à `11.84 %`
- `type_com` (catégorielle) : V de Cramér = `0.0582`, taux de `9.17 %` à `13.74 %`
- `activite` (catégorielle) : V de Cramér = `0.0553`, taux de `8.99 %` à `13.84 %`

## Visualisations générées

- `1_axe_financier.png`
- `2_axe_spatial_code_cr.png`
- `2_axe_spatial_dept_top_bottom.png`
- `3_axe_autres_effectif_age.png`
- `3_axe_autres_categorielles.png`
