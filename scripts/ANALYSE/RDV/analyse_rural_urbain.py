"""
Analyse explicative des écarts de taux de pénétration entre départements
(ruraux vs urbains / métropolitains).

Ne modifie aucune donnée : croise `DATA/cleaned/base_prospect_nettoyee.csv`
au niveau départemental pour identifier quels profils d'entreprises expliquent
les écarts de taux de pénétration (`rdv`).

Sorties dans `outputs/ANALYSE/RDV/` :
  - `profils_departements.csv`
  - `correlations_departements.csv`
  - `analyse_rural_vs_urbain.png`
  - `rapport_rural_urbain.md`
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CSV_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJECT_ROOT / "DATA/cleaned/base_prospect_nettoyee.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs/ANALYSE/RDV"


def main() -> None:
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Fichier introuvable : {CSV_PATH}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CSV_PATH)

    # Agrégation fiable par département (on filtre n >= 30 pour éviter le bruit des très petits volumes)
    dept_df = df.groupby("dept", observed=True).agg(
        n=("rdv", "count"),
        nb_rdv=("rdv", "sum"),
        taux_pct=("rdv", lambda s: float(s.mean() * 100)),
        effectif_median=("effectif", "median"),
        ca_median=("ca_total_FL", "median"),
        age_median=("age", "median"),
        endettement_median=("endettement", "median"),
        pct_ca_export=("ca_export_FK", lambda s: float((s > 0).mean() * 100)),
        pct_chgt_dir_1=("chgt_dir", lambda s: float((s.astype(str) == "1").mean() * 100)),
        pct_chgt_dir_nr=("chgt_dir", lambda s: float((s.astype(str) == "Non renseigné").mean() * 100)),
    ).reset_index()

    dept_valid = dept_df[dept_df["n"] >= 30].copy()
    dept_valid.to_csv(OUTPUT_DIR / "profils_departements.csv", index=False, encoding="utf-8-sig")

    # Corrélations de Spearman au niveau départemental avec taux_pct
    features = [
        ("n", "Volume de prospects (densité économique)"),
        ("effectif_median", "Effectif médian"),
        ("ca_median", "CA total médian"),
        ("age_median", "Âge médian des entreprises"),
        ("endettement_median", "Endettement médian"),
        ("pct_ca_export", "% d'entreprises exportatrices"),
        ("pct_chgt_dir_1", "% avec changement de direction"),
        ("pct_chgt_dir_nr", "% chgt_dir Non renseigné"),
    ]

    corr_rows = []
    for col, label in features:
        rho, p_val = stats.spearmanr(dept_valid["taux_pct"], dept_valid[col])
        corr_rows.append({
            "indicateur": col,
            "description": label,
            "spearman_rho": round(float(rho), 4),
            "p_value": float(p_val),
        })

    corr_df = pd.DataFrame(corr_rows).sort_values("spearman_rho", key=lambda s: s.abs(), ascending=False)
    corr_df.to_csv(OUTPUT_DIR / "correlations_departements.csv", index=False, encoding="utf-8-sig")

    # Comparaison Top 15 vs Bottom 15 départements
    top15 = dept_valid.sort_values("taux_pct", ascending=False).head(15)
    bot15 = dept_valid.sort_values("taux_pct", ascending=True).head(15)

    # Graphique 2 panneaux
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Panneau 1 : Volume vs Taux de pénétration
    rho_n, p_n = stats.spearmanr(dept_valid["n"], dept_valid["taux_pct"])
    axes[0].scatter(dept_valid["n"], dept_valid["taux_pct"], alpha=0.7, color="#1f77b4", edgecolors="white", s=55)
    for _, r in pd.concat([top15.head(4), bot15.head(4)]).iterrows():
        axes[0].annotate(str(r["dept"]), (r["n"], r["taux_pct"]), fontsize=8, xytext=(4, 3), textcoords="offset points")
    axes[0].set_xscale("log")
    axes[0].set_xlabel("Nombre de prospects par département (échelle log)")
    axes[0].set_ylabel("Taux de pénétration RDV (%)")
    axes[0].set_title(f"Densité de prospects vs Pénétration\n(Spearman ρ = {rho_n:.3f}, p = {p_n:.2e})")
    axes[0].grid(True, linestyle="--", alpha=0.35)

    # Panneau 2 : Facteurs explicatifs (Top 15 vs Bottom 15)
    comp_labels = ["Volume moy.\n(÷100)", "Âge médian\n(ans)", "CA médian\n(k€ ÷100)", "% Export"]
    top_vals = [
        top15["n"].mean() / 100,
        top15["age_median"].mean(),
        top15["ca_median"].mean() / 100,
        top15["pct_ca_export"].mean(),
    ]
    bot_vals = [
        bot15["n"].mean() / 100,
        bot15["age_median"].mean(),
        bot15["ca_median"].mean() / 100,
        bot15["pct_ca_export"].mean(),
    ]
    x = range(len(comp_labels))
    w = 0.35
    axes[1].bar([i - w / 2 for i in x], top_vals, width=w, label="Top 15 (taux élevé)", color="#2ca02c")
    axes[1].bar([i + w / 2 for i in x], bot_vals, width=w, label="Bottom 15 (taux faible)", color="#ff7f0e")
    axes[1].set_xticks(list(x))
    axes[1].set_xticklabels(comp_labels)
    axes[1].set_title("Profil moyen : Top 15 vs Bottom 15 départements")
    axes[1].legend(frameon=False)
    axes[1].grid(axis="y", linestyle="--", alpha=0.35)

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "analyse_rural_vs_urbain.png", dpi=150)
    plt.close(fig)

    # Rapport Markdown
    corr_lines = [
        f"- **{r['description']}** (`{r['indicateur']}`) : Spearman ρ = `{r['spearman_rho']:.3f}` (p = `{r['p_value']:.2e}`)"
        for _, r in corr_df.iterrows()
    ]
    with open(OUTPUT_DIR / "rapport_rural_urbain.md", "w", encoding="utf-8") as f:
        f.write(
            "# Pourquoi le taux de pénétration diffère entre départements ruraux et urbains ?\n\n"
            f"- **Départements analysés** (`n ≥ 30`) : {len(dept_valid)}\n"
            f"- **Taux moyen Top 15** : {top15['taux_pct'].mean():.2f} % (volume moyen : {top15['n'].mean():.0f} prospects)\n"
            f"- **Taux moyen Bottom 15** : {bot15['taux_pct'].mean():.2f} % (volume moyen : {bot15['n'].mean():.0f} prospects)\n\n"
            "## Facteurs corrélés au taux de pénétration départemental (Spearman)\n\n"
            + "\n".join(corr_lines) + "\n"
        )

    print(f"Analyse rural/urbain terminée -> {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()
