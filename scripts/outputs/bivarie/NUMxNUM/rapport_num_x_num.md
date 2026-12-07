# Analyse bivariée NUM × NUM

- **Source** : `..\..\..\DATA\cleaned\base_prospect_nettoyee.csv`
- **Variables analysées (8)** : `effectif`, `ca_total_FL`, `ca_export_FK`, `endettement`, `evo_benefice`, `ratio_benef`, `evo_effectif`, `age`
- **Paires analysées** : 28

## Top 10 des corrélations (Spearman |ρ|)

- `effectif` vs `ca_total_FL` : Spearman ρ = `0.692`, Pearson r = `0.586`, Kendall τ = `0.520`
- `evo_benefice` vs `ratio_benef` : Spearman ρ = `0.400`, Pearson r = `0.001`, Kendall τ = `0.293`
- `ca_total_FL` vs `ca_export_FK` : Spearman ρ = `0.342`, Pearson r = `0.276`, Kendall τ = `0.255`
- `endettement` vs `ratio_benef` : Spearman ρ = `0.336`, Pearson r = `0.001`, Kendall τ = `0.221`
- `effectif` vs `ca_export_FK` : Spearman ρ = `0.267`, Pearson r = `0.141`, Kendall τ = `0.198`
- `evo_effectif` vs `age` : Spearman ρ = `-0.200`, Pearson r = `-0.056`, Kendall τ = `-0.137`
- `endettement` vs `age` : Spearman ρ = `0.194`, Pearson r = `0.175`, Kendall τ = `0.136`
- `ca_total_FL` vs `age` : Spearman ρ = `0.183`, Pearson r = `0.050`, Kendall τ = `0.118`
- `effectif` vs `age` : Spearman ρ = `0.162`, Pearson r = `0.058`, Kendall τ = `0.111`
- `ca_export_FK` vs `age` : Spearman ρ = `0.130`, Pearson r = `0.033`, Kendall τ = `0.091`
