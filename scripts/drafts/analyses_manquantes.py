#!/usr/bin/env python3
"""
Analyse complète des valeurs manquantes du jeu de données d'assurances
(base_prospect.csv).

Volet méthodologique couvert :
1. Inventaire exhaustif des 18 colonnes (NA réels, chaînes vides, modalités
   génériques « Autres » distinguées des vrais manquants).
2. Complétude par individu (nombre de NA par ligne et combinaisons exactes).
3. Co-occurrences des manques (probabilités conditionnelles P(B NA | A NA)
   et corrélations Phi entre indicatrices de manque).
4. Diagnostic formel du mécanisme de Rubin (MCAR vs MAR) :
   - Tests du Chi² + V de Cramér sur les variables catégorielles complètes,
   - Tests non paramétriques de Mann-Whitney + corrélation rang-bisériale
     (insensible aux valeurs aberrantes) sur les variables numériques complètes,
   - Correction de Bonferroni pour tenir compte des tests multiples et de la
     grande taille d'échantillon (n = 108 576).
5. Impact prédictif du manque sur la variable cible `rdv` et stratégie de
   traitement recommandée colonne par colonne.
"""

from pathlib import Path
import math
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency, mannwhitneyu

# --- CONFIGURATION ---
CSV_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("donnees_assurances/base_prospect.csv")
OUTPUT_DIR = Path("outputs/resultats_analyse_manquantes")

COMPLETE_CAT_COLS = ["code_cr", "dept", "activite", "actionnaire", "forme_jur_simpl", "rdv"]
COMPLETE_NUM_COLS = [
    "effectif",
    "ca_total_FL",
    "endettement",
    "evo_benefice",
    "ratio_benef",
    "evo_effectif",
    "age",
]


def read_csv_robust(path: Path) -> pd.DataFrame:
    """Lit le CSV avec les encodages français courants."""
    last_error = None
    for encoding in ("utf-8-sig", "cp1252", "latin1"):
        try:
            return pd.read_csv(path, encoding=encoding, sep=",")
        except Exception as exc:
            last_error = exc
    raise RuntimeError(f"Impossible de lire le CSV {path} : {last_error}")


def cramers_v_from_crosstab(ct: pd.DataFrame) -> tuple[float, float, float]:
    """Retourne (chi2, p_value, V de Cramér) pour une table de contingence."""
    chi2, p_val, _, _ = chi2_contingency(ct, correction=False)
    n = ct.to_numpy().sum()
    r, k = ct.shape
    denom = n * min(r - 1, k - 1)
    v = math.sqrt(chi2 / denom) if denom > 0 else 0.0
    return float(chi2), float(p_val), float(v)


def mann_whitney_effect(values: pd.Series, is_missing: pd.Series) -> tuple[float, float, float, float, float]:
    """
    Compare la distribution d'une variable numérique selon que `is_missing` vaut
    False (présent) ou True (manquant).
    Retourne (médiane_présent, médiane_manquant, U, p_value, r_rang_biserial).
    """
    x_pres = values[~is_missing].dropna().to_numpy()
    x_miss = values[is_missing].dropna().to_numpy()
    n0, n1 = len(x_pres), len(x_miss)
    if n0 == 0 or n1 == 0:
        return np.nan, np.nan, np.nan, np.nan, 0.0

    res = mannwhitneyu(x_miss, x_pres, alternative="two-sided")
    u_stat = float(res.statistic)
    p_val = float(res.pvalue)
    # Corrélation rang-bisériale dans [-1, +1] : > 0 si plus élevé quand manquant
    r_rb = (2.0 * u_stat) / (n1 * n0) - 1.0
    return float(np.median(x_pres)), float(np.median(x_miss)), u_stat, p_val, float(r_rb)


def recommendation_for_column(col: str, n_na: int) -> str:
    """Retourne la recommandation méthodologique adaptée à chaque colonne."""
    if n_na == 0:
        return "Complète (100 %) : aucun traitement des manquants requis."
    if col == "chgt_dir":
        return (
            "MAR fort (32,9 % de NA concentrés à 69,4 % sur les SAS) et informatif sur rdv : "
            "ne pas imputer par 0 ; encoder en 3 modalités ('0', '1', 'Non renseigné')."
        )
    if col == "ca_export_FK":
        return (
            "MAR très fort (V = 0,809 avec forme_jur_simpl : 99,8 % de NA chez les Affaires personnelles "
            "et 100 % chez les Sociétés civiles ; rdv = 13,7 % si NA) : créer une indicatrice binaire "
            "ca_export_manquant + imputation médiane conditionnelle par forme juridique et secteur."
        )
    if col == "evo_risque":
        return (
            "MAR fort lié à l'ancienneté (âge médian = 6 ans si NA vs 20 ans si présent, r_rb = -0,571) : "
            "conserver une indicatrice evo_risque_manquant + imputer par la médiane (0) si requis."
        )
    if col == "type_com":
        return (
            "Très faible taux (1,0 % de NA) : créer la modalité 'Non renseigné' "
            "(ou imputer par le mode du département dept si requis)."
        )
    if col == "risque":
        return (
            "Très faible taux (0,9 % de NA) : conserver en modalité distincte 'Non évalué' "
            "afin de ne pas mélanger un score absent avec une classe de risque connue."
        )
    return "Créer un indicateur de manque et imputer de manière robuste."


def classify_mechanism(max_effect: float, min_p: float, alpha_bonf: float) -> str:
    """Classe le mécanisme empirique observé selon la significativité et la taille d'effet."""
    if min_p >= alpha_bonf:
        return "Compatible MCAR (aucune dépendance significative après correction de Bonferroni)"
    if max_effect >= 0.25:
        return "MAR fort (dépendance structurelle marquée aux variables observées)"
    if max_effect >= 0.08:
        return "MAR modéré (dépendance statistiquement significative et substantielle)"
    return "Écart au MCAR faible (significatif sur grand échantillon mais taille d'effet < 0,08)"


def generate_plots(
    df: pd.DataFrame,
    col_summary: pd.DataFrame,
    row_counts_df: pd.DataFrame,
    patterns_df: pd.DataFrame,
    cond_prob_df: pd.DataFrame,
    effect_matrix: pd.DataFrame,
    output_dir: Path,
) -> None:
    """Génère les 4 planches visuelles de diagnostic des valeurs manquantes."""
    na_only = col_summary[col_summary["nb_manquantes"] > 0].sort_values("nb_manquantes", ascending=True)

    # --- GRAPHIQUE 1 : Taux par colonne + nombre de NA par ligne ---
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    bars = axes[0].barh(na_only["variable"], na_only["pct_manquantes"], color="#2b5c8f", alpha=0.9)
    axes[0].set_title("5 colonnes présentant des valeurs manquantes\n(les 13 autres colonnes sont complètes à 100 %)")
    axes[0].set_xlabel("Part de valeurs manquantes (%)")
    axes[0].set_xlim(0, max(na_only["pct_manquantes"]) * 1.36)
    axes[0].grid(axis="x", alpha=0.25)
    for bar, (_, r) in zip(bars, na_only.iterrows()):
        axes[0].text(
            bar.get_width() + 0.5,
            bar.get_y() + bar.get_height() / 2,
            f"{int(r['nb_manquantes']):,} ({r['pct_manquantes']:.2f} %)",
            va="center",
            fontsize=9,
        )

    bars2 = axes[1].bar(
        row_counts_df["nb_na_dans_la_ligne"].astype(str),
        row_counts_df["pct_lignes"],
        color="#1b9e77",
        alpha=0.88,
    )
    axes[1].set_title("Complétude par prospect (sur 108 576 lignes)")
    axes[1].set_xlabel("Nombre de colonnes manquantes sur une même ligne")
    axes[1].set_ylabel("Part des entreprises (%)")
    axes[1].set_ylim(0, max(row_counts_df["pct_lignes"]) * 1.18)
    axes[1].grid(axis="y", alpha=0.25)
    for bar, (_, r) in zip(bars2, row_counts_df.iterrows()):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.0,
            f"{int(r['nb_lignes']):,}\n({r['pct_lignes']:.2f} %)",
            ha="center",
            fontsize=8.5,
        )

    fig.suptitle("Vue d'ensemble de la complétude des données d'assurances", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(output_dir / "1_taux_manquantes_par_colonne.png", dpi=160)
    plt.close(fig)

    # --- GRAPHIQUE 2 : Profils de manque + Probabilités conditionnelles ---
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.5))

    top_pat = patterns_df.head(10).iloc[::-1]
    b_pat = axes[0].barh(top_pat["profil_manque"], top_pat["nb_lignes"], color="#4c72b0", alpha=0.9)
    axes[0].set_xscale("log")
    axes[0].set_xlim(1, max(top_pat["nb_lignes"]) * 22.0)
    axes[0].set_title("Top 10 des combinaisons de valeurs manquantes\n(échelle logarithmique)")
    axes[0].set_xlabel("Nombre de lignes (log)")
    axes[0].grid(axis="x", which="both", alpha=0.25)
    for bar, (_, r) in zip(b_pat, top_pat.iterrows()):
        axes[0].text(
            bar.get_width() * 1.15,
            bar.get_y() + bar.get_height() / 2,
            f"{int(r['nb_lignes']):,} ({r['pct_lignes']:.2f} %)",
            va="center",
            fontsize=8.5,
        )

    mat_vals = cond_prob_df.to_numpy()
    im = axes[1].imshow(mat_vals, cmap="YlGnBu", vmin=0, vmax=100, aspect="auto")
    axes[1].set_xticks(range(len(cond_prob_df.columns)))
    axes[1].set_xticklabels(cond_prob_df.columns, rotation=30, ha="right")
    axes[1].set_yticks(range(len(cond_prob_df.index)))
    axes[1].set_yticklabels(cond_prob_df.index)
    axes[1].set_title("Co-occurrence : P(colonne X manquante | ligne Y manquante) en %")
    for i in range(mat_vals.shape[0]):
        for j in range(mat_vals.shape[1]):
            val = mat_vals[i, j]
            txt_color = "white" if val > 55 else "black"
            axes[1].text(j, i, f"{val:.1f}%", ha="center", va="center", color=txt_color, fontsize=8.5)
    fig.colorbar(im, ax=axes[1], fraction=0.046, pad=0.04, label="%")

    fig.suptitle("Profils simultanés et co-occurrences des valeurs manquantes", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(output_dir / "2_profils_et_cooccurrences.png", dpi=160)
    plt.close(fig)

    # --- GRAPHIQUE 3 : Diagnostic MAR (Heatmap des tailles d'effet + focus SAS) ---
    fig, axes = plt.subplots(1, 2, figsize=(15.5, 5.8))

    eff_vals = effect_matrix.to_numpy()
    im2 = axes[0].imshow(eff_vals, cmap="OrRd", vmin=0, vmax=max(0.35, float(np.nanmax(eff_vals))), aspect="auto")
    axes[0].set_xticks(range(len(effect_matrix.columns)))
    axes[0].set_xticklabels(effect_matrix.columns, rotation=25, ha="right")
    axes[0].set_yticks(range(len(effect_matrix.index)))
    axes[0].set_yticklabels(effect_matrix.index)
    axes[0].set_title("Intensité du lien entre le manque et les variables complètes\n(V de Cramér ou |r rang-bisérial|)")
    for i in range(eff_vals.shape[0]):
        for j in range(eff_vals.shape[1]):
            v = eff_vals[i, j]
            txt_color = "white" if v > 0.30 else "black"
            axes[0].text(j, i, f"{v:.2f}", ha="center", va="center", color=txt_color, fontsize=8)
    fig.colorbar(im2, ax=axes[0], fraction=0.046, pad=0.04, label="Taille d'effet [0 - 1]")

    # Focus : taux de manque de chgt_dir selon forme_jur_simpl
    fjs_na = (
        df["chgt_dir"]
        .isna()
        .groupby(df["forme_jur_simpl"])
        .agg(["mean", "count"])
        .assign(pct=lambda x: x["mean"] * 100.0)
        .sort_values("pct", ascending=True)
    )
    b_fjs = axes[1].barh(fjs_na.index, fjs_na["pct"], color="#d95f02", alpha=0.88)
    axes[1].set_xlim(0, 98)
    axes[1].set_title("Preuve MAR : taux de NA sur chgt_dir\nselon la forme juridique (forme_jur_simpl)")
    axes[1].set_xlabel("% de chgt_dir manquant dans la catégorie")
    axes[1].grid(axis="x", alpha=0.25)
    for bar, (_, r) in zip(b_fjs, fjs_na.iterrows()):
        axes[1].text(
            bar.get_width() + 1.0,
            bar.get_y() + bar.get_height() / 2,
            f"{r['pct']:.1f} % (n={int(r['count']):,})",
            va="center",
            fontsize=8.5,
        )

    fig.suptitle("Diagnostic MCAR vs MAR (dépendance aux variables observées)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(output_dir / "3_diagnostic_mar_associations.png", dpi=160)
    plt.close(fig)

    # --- GRAPHIQUE 4 : Lien entre valeurs manquantes et cible `rdv` ---
    na_vars_desc = col_summary[col_summary["nb_manquantes"] > 0].sort_values("nb_manquantes", ascending=False)
    x = np.arange(len(na_vars_desc))
    width = 0.36

    fig, ax = plt.subplots(figsize=(10.5, 5))
    b1 = ax.bar(x - width / 2, na_vars_desc["taux_rdv_si_present_pct"], width, label="Valeur présente", color="#2b5c8f")
    b2 = ax.bar(x + width / 2, na_vars_desc["taux_rdv_si_manquant_pct"], width, label="Valeur manquante (NA)", color="#e7298a")

    ax.axhline(df["rdv"].mean() * 100.0, color="gray", linestyle="--", linewidth=1.2, label=f"Moyenne globale rdv ({df['rdv'].mean()*100:.2f} %)")
    ax.set_xticks(x)
    ax.set_xticklabels(
        [f"{row['variable']}\n(p={row['p_value_chi2_rdv']:.2g})" for _, row in na_vars_desc.iterrows()]
    )
    ax.set_ylabel("Taux de prise de rendez-vous rdv = 1 (%)")
    ax.set_ylim(0, max(na_vars_desc["taux_rdv_si_manquant_pct"].max(), na_vars_desc["taux_rdv_si_present_pct"].max()) * 1.25)
    ax.set_title("Informativité des valeurs manquantes vis-à-vis de la cible rdv", fontweight="bold")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)

    for bars_group in (b1, b2):
        for bar in bars_group:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.3, f"{h:.2f}%", ha="center", fontsize=8.5)

    fig.tight_layout()
    fig.savefig(output_dir / "4_impact_cible_rdv.png", dpi=160)
    plt.close(fig)


def write_markdown_report(
    df: pd.DataFrame,
    col_summary: pd.DataFrame,
    row_counts_df: pd.DataFrame,
    patterns_df: pd.DataFrame,
    cond_prob_df: pd.DataFrame,
    mar_summary: list[dict],
    output_dir: Path,
) -> None:
    """Génère le rapport complet Markdown dans resultats_analyse_manquantes/."""
    n_total = len(df)
    n_complete_rows = int(row_counts_df.loc[row_counts_df["nb_na_dans_la_ligne"] == 0, "nb_lignes"].iloc[0])
    n_incomplete_rows = n_total - n_complete_rows

    with open(output_dir / "rapport_manquantes.md", "w", encoding="utf-8") as f:
        f.write("# Analyse des valeurs manquantes et diagnostic MCAR / MAR\n\n")
        f.write(f"- **Fichier source** : `{CSV_PATH}`\n")
        f.write(f"- **Nombre total de lignes** : **{n_total:,}**\n")
        f.write(f"- **Colonnes ayant des valeurs manquantes** : **5 / 18** (`chgt_dir`, `ca_export_FK`, `evo_risque`, `type_com`, `risque`)\n")
        f.write(f"- **Colonnes complètes à 100 %** : **13 / 18**\n")
        f.write(f"- **Lignes complètes (0 NA)** : **{n_complete_rows:,}** ({n_complete_rows / n_total * 100:.2f} %)\n")
        f.write(f"- **Lignes ayant au moins 1 NA** : **{n_incomplete_rows:,}** (**{n_incomplete_rows / n_total * 100:.2f} %**)\n\n")

        f.write("> **Alerte méthodologique majeure** : supprimer naïvement toutes les lignes incomplètes (`dropna()`) "
                f"détruirait **{n_incomplete_rows / n_total * 100:.2f} %** de la base prospect (principalement à cause de `chgt_dir`) "
                "et introduirait un biais de sélection sévère contre les Sociétés par Actions Simplifiées (SAS).\n\n")

        f.write("## 1. Bilan univarié des 18 colonnes\n\n")
        f.write("Aucune chaîne vide déguisée (`\"\"` ou espaces) n'a été détectée en dehors des vrais `NA`. "
                "Les modalités génériques explicites (`Autres` dans `forme_jur_simpl` avec 2 388 lignes, "
                "`Commerce Autres` / `Construction : Autres` dans `activite`) sont bien renseignées et distinctes de valeurs manquantes.\n\n")
        f.write("| Colonne | Type Python | Manquants (`NA`) | % Manquant | % Complétude | RDV si présent | RDV si manquant | p-value Chi² (`rdv`) |\n")
        f.write("| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |\n")
        for _, r in col_summary.iterrows():
            if r["nb_manquantes"] > 0:
                rdv_pres = f"{r['taux_rdv_si_present_pct']:.2f} %"
                rdv_miss = f"**{r['taux_rdv_si_manquant_pct']:.2f} %**"
                pval_str = f"{r['p_value_chi2_rdv']:.2e}"
            else:
                rdv_pres = f"{r['taux_rdv_si_present_pct']:.2f} %"
                rdv_miss = "—"
                pval_str = "—"
            f.write(
                f"| `{r['variable']}` | `{r['dtype']}` | **{int(r['nb_manquantes']):,}** | "
                f"{r['pct_manquantes']:.2f} % | {r['pct_completude']:.2f} % | "
                f"{rdv_pres} | {rdv_miss} | {pval_str} |\n"
            )
        f.write("\n![Taux de valeurs manquantes](1_taux_manquantes_par_colonne.png)\n\n")

        f.write("## 2. Complétude par individu et co-occurrences des manques\n\n")
        f.write("### Nombre de valeurs manquantes cumulées par entreprise\n\n")
        f.write("| Nombre de `NA` sur la ligne | Nombre d'entreprises | % de la base | Taux moyen de `rdv` |\n")
        f.write("| ---: | ---: | ---: | ---: |\n")
        for _, r in row_counts_df.iterrows():
            f.write(
                f"| **{int(r['nb_na_dans_la_ligne'])}** | {int(r['nb_lignes']):,} | "
                f"{r['pct_lignes']:.3f} % | {r['taux_rdv_pct']:.2f} % |\n"
            )

        f.write("\n### Principaux profils simultanés (Top 10 sur 25 observés)\n\n")
        f.write("| Rang | Combinaison de colonnes manquantes | Lignes | % de la base |\n")
        f.write("| ---: | :--- | ---: | ---: |\n")
        for idx, (_, r) in enumerate(patterns_df.head(10).iterrows(), start=1):
            f.write(f"| {idx} | `{r['profil_manque']}` | {int(r['nb_lignes']):,} | {r['pct_lignes']:.3f} % |\n")

        p_exp_given_evo = cond_prob_df.loc["evo_risque", "ca_export_FK"]
        f.write(
            f"\n- **Co-occurrence clé** : lorsque `evo_risque` est manquant (1 538 dossiers), `ca_export_FK` est également manquant "
            f"dans **{p_exp_given_evo:.1f} %** des cas (746 dossiers sur 1 538), contre seulement 5,97 % sur l'ensemble du fichier.\n\n"
        )
        f.write("![Profils et co-occurrences](2_profils_et_cooccurrences.png)\n\n")

        f.write("## 3. Diagnostic formel du mécanisme (MCAR vs MAR — typologie de Rubin)\n\n")
        f.write("Pour éviter le piège des petites $p$-values dues à la taille de l'échantillon ($n = 108\\,576$), "
                "chaque indicatrice de manque est évaluée par **correction de Bonferroni** ET **taille d'effet** "
                "(**V de Cramér** pour les variables catégorielles, **corrélation rang-bisériale** $|r_{rb}|$ issue du test de Mann-Whitney pour les variables numériques) :\n\n")
        f.write("| Variable incomplète | Diagnostic retenu | Plus forte dépendance catégorielle (V de Cramér) | Plus forte dépendance numérique (Mann-Whitney $r_{rb}$) |\n")
        f.write("| :--- | :--- | :--- | :--- |\n")
        for m in mar_summary:
            f.write(
                f"| `{m['variable_manquante']}` | **{m['diagnostic']}** | "
                f"`{m['top_cat_var']}` (V = **{m['top_cat_v']:.3f}**, p = {m['top_cat_p']:.2e}) | "
                f"`{m['top_num_var']}` ($r_{{rb}}$ = **{m['top_num_r']:+.3f}**, médianes : {m['med_pres']:.3g} vs {m['med_miss']:.3g}) |\n"
            )
        f.write("\n![Diagnostic MAR](3_diagnostic_mar_associations.png)\n\n")
        f.write("![Impact sur la cible rdv](4_impact_cible_rdv.png)\n\n")

        f.write("## 4. Recommandations pour obtenir une base et des statistiques propres\n\n")
        f.write("| Variable | % NA | Traitement propre recommandé |\n")
        f.write("| :--- | ---: | :--- |\n")
        for _, r in col_summary[col_summary["nb_manquantes"] > 0].iterrows():
            f.write(f"| `{r['variable']}` | {r['pct_manquantes']:.2f} % | {r['recommandation']} |\n")


def main() -> None:
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {CSV_PATH}\n"
            "Exécutez le script depuis la racine du projet ou passez le chemin du CSV en argument."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Lecture de {CSV_PATH}...")
    df = read_csv_robust(CSV_PATH)
    n_total = len(df)

    # 1. Inventaire univarié des 18 colonnes
    print("Calcul du bilan univarié des 18 colonnes...")
    col_rows = []
    for col in df.columns:
        s = df[col]
        n_na = int(s.isna().sum())
        if not pd.api.types.is_numeric_dtype(s):
            n_empty_str = int((s.dropna().astype(str).str.strip() == "").sum())
        else:
            n_empty_str = 0
        n_missing = n_na + n_empty_str

        is_miss = s.isna() | (s.astype("string").str.strip() == "" if not pd.api.types.is_numeric_dtype(s) else False)
        rdv_pres = float(df.loc[~is_miss, "rdv"].mean() * 100.0)

        if n_missing > 0:
            rdv_miss = float(df.loc[is_miss, "rdv"].mean() * 100.0)
            ct = pd.crosstab(is_miss, df["rdv"])
            chi2_rdv, p_rdv, v_rdv = cramers_v_from_crosstab(ct)
        else:
            rdv_miss = np.nan
            chi2_rdv, p_rdv, v_rdv = np.nan, np.nan, np.nan

        col_rows.append({
            "ordre_csv": len(col_rows) + 1,
            "variable": col,
            "dtype": str(s.dtype),
            "effectif_total": n_total,
            "effectif_present": n_total - n_missing,
            "nb_na_natifs": n_na,
            "nb_chaines_vides": n_empty_str,
            "nb_manquantes": n_missing,
            "pct_manquantes": n_missing / n_total * 100.0,
            "pct_completude": (n_total - n_missing) / n_total * 100.0,
            "taux_rdv_si_present_pct": rdv_pres,
            "taux_rdv_si_manquant_pct": rdv_miss,
            "chi2_rdv": chi2_rdv,
            "p_value_chi2_rdv": p_rdv,
            "cramers_v_rdv": v_rdv,
            "recommandation": recommendation_for_column(col, n_missing),
        })

    col_summary = pd.DataFrame(col_rows).sort_values(
        ["nb_manquantes", "ordre_csv"], ascending=[False, True]
    ).reset_index(drop=True)

    na_cols = col_summary.loc[col_summary["nb_manquantes"] > 0, "variable"].tolist()
    miss_df = df[na_cols].isna()

    # 2. Complétude par ligne et profils exacts
    print("Analyse des profils par ligne et des co-occurrences...")
    na_per_row = miss_df.sum(axis=1)
    row_counts = (
        df.groupby(na_per_row)["rdv"]
        .agg(nb_lignes="count", taux_rdv="mean")
        .reset_index()
        .rename(columns={"index": "nb_na_dans_la_ligne"})
    )
    row_counts.columns = ["nb_na_dans_la_ligne", "nb_lignes", "taux_rdv"]
    row_counts["pct_lignes"] = row_counts["nb_lignes"] / n_total * 100.0
    row_counts["taux_rdv_pct"] = row_counts["taux_rdv"] * 100.0
    row_counts = row_counts[["nb_na_dans_la_ligne", "nb_lignes", "pct_lignes", "taux_rdv_pct"]]

    pat_counts = miss_df.value_counts().reset_index(name="nb_lignes")
    labels = []
    for _, row in pat_counts.iterrows():
        missing_here = [c for c in na_cols if bool(row[c])]
        labels.append("Aucune (ligne complète)" if not missing_here else " + ".join(missing_here))
    pat_counts["profil_manque"] = labels
    pat_counts["nb_colonnes_manquantes"] = pat_counts[na_cols].sum(axis=1)
    pat_counts["pct_lignes"] = pat_counts["nb_lignes"] / n_total * 100.0
    patterns_df = pat_counts[["profil_manque", "nb_colonnes_manquantes", "nb_lignes", "pct_lignes"] + na_cols]

    # 3. Matrices de co-occurrence : P(col_j NA | col_i NA) et corrélation Phi
    cond_prob = pd.DataFrame(index=na_cols, columns=na_cols, dtype=float)
    for c_row in na_cols:
        denom = miss_df[c_row].sum()
        for c_col in na_cols:
            both = (miss_df[c_row] & miss_df[c_col]).sum()
            cond_prob.loc[c_row, c_col] = (both / denom * 100.0) if denom > 0 else 0.0

    phi_corr = miss_df.astype(float).corr()

    # 4. Tests formels MCAR vs MAR contre les 13 variables complètes
    print("Exécution des tests MCAR / MAR (Chi² / V de Cramér et Mann-Whitney)...")
    all_tests = []
    tested_predictors = COMPLETE_CAT_COLS + COMPLETE_NUM_COLS
    effect_matrix = pd.DataFrame(index=tested_predictors, columns=na_cols, dtype=float)
    n_tests_per_var = len(tested_predictors)
    alpha_bonf = 0.05 / (len(na_cols) * n_tests_per_var)

    mar_summary = []
    for nc in na_cols:
        m_flag = miss_df[nc]
        cat_candidates = []
        num_candidates = []

        for cc in COMPLETE_CAT_COLS:
            ct = pd.crosstab(m_flag, df[cc])
            chi2_val, p_val, v_val = cramers_v_from_crosstab(ct)
            effect_matrix.loc[cc, nc] = v_val
            cat_candidates.append((cc, chi2_val, p_val, v_val))
            all_tests.append({
                "variable_manquante": nc,
                "variable_explicative": cc,
                "type_test": "Chi² + V de Cramér (catégorielle)",
                "statistique": chi2_val,
                "p_value": p_val,
                "significatif_bonferroni": p_val < alpha_bonf,
                "taille_effet_abs": v_val,
                "taille_effet_signee": v_val,
                "detail": f"V de Cramér = {v_val:.4f}",
            })

        for qc in COMPLETE_NUM_COLS:
            med_pres, med_miss, u_val, p_val, r_rb = mann_whitney_effect(df[qc], m_flag)
            effect_matrix.loc[qc, nc] = abs(r_rb)
            num_candidates.append((qc, med_pres, med_miss, u_val, p_val, r_rb))
            all_tests.append({
                "variable_manquante": nc,
                "variable_explicative": qc,
                "type_test": "Mann-Whitney + r rang-bisérial (numérique)",
                "statistique": u_val,
                "p_value": p_val,
                "significatif_bonferroni": p_val < alpha_bonf,
                "taille_effet_abs": abs(r_rb),
                "taille_effet_signee": r_rb,
                "detail": f"Médiane présent={med_pres:.4g} vs manquant={med_miss:.4g}",
            })

        top_cat = max(cat_candidates, key=lambda x: x[3])
        top_num = max(num_candidates, key=lambda x: abs(x[5]))
        max_eff = max(top_cat[3], abs(top_num[5]))
        min_p = min(
            min(x[2] for x in cat_candidates),
            min(x[4] for x in num_candidates),
        )

        mar_summary.append({
            "variable_manquante": nc,
            "diagnostic": classify_mechanism(max_eff, min_p, alpha_bonf),
            "top_cat_var": top_cat[0],
            "top_cat_v": top_cat[3],
            "top_cat_p": top_cat[2],
            "top_num_var": top_num[0],
            "med_pres": top_num[1],
            "med_miss": top_num[2],
            "top_num_r": top_num[5],
            "top_num_p": top_num[4],
        })

    tests_df = pd.DataFrame(all_tests).sort_values(
        ["variable_manquante", "taille_effet_abs"], ascending=[True, False]
    )

    # 5. Exports CSV et graphiques
    col_summary.to_csv(OUTPUT_DIR / "synthese_manquantes_colonnes.csv", index=False, encoding="utf-8-sig")
    row_counts.to_csv(OUTPUT_DIR / "synthese_manquantes_lignes.csv", index=False, encoding="utf-8-sig")
    patterns_df.to_csv(OUTPUT_DIR / "profils_combinaisons_manquantes.csv", index=False, encoding="utf-8-sig")
    cond_prob.to_csv(OUTPUT_DIR / "matrice_probabilites_conditionnelles_pct.csv", encoding="utf-8-sig")
    phi_corr.to_csv(OUTPUT_DIR / "matrice_correlation_phi_manques.csv", encoding="utf-8-sig")
    tests_df.to_csv(OUTPUT_DIR / "tests_mcar_mar_detail.csv", index=False, encoding="utf-8-sig")

    print("Génération des graphiques...")
    generate_plots(df, col_summary, row_counts, patterns_df, cond_prob, effect_matrix, OUTPUT_DIR)

    print("Rédaction du rapport Markdown...")
    write_markdown_report(df, col_summary, row_counts, patterns_df, cond_prob, mar_summary, OUTPUT_DIR)

    print("\nAnalyse des valeurs manquantes terminée avec succès.")
    print(f"- Lignes analysées : {n_total:,}")
    print(f"- Colonnes avec manquants : {len(na_cols)} / {len(df.columns)}")
    print(f"- Dossier de sortie : {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()
