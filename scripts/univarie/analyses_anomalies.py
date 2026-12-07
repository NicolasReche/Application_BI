#!/usr/bin/env python3
"""
Analyse unifiée des anomalies (valeurs erronées, manquantes et aberrantes)
pour chaque variable de base_prospect.csv.

Organisation des sorties :
    résultats_analyses/
        <nom_variable>/
            profil.ipynb          (notebook complet : distribution, anomalies, corrélations, avant/après nettoyage, avis argumenté)
            profil_brut_vs_nettoye.png
            correlations_manquantes.png (si applicable)
            ...
"""

from pathlib import Path
import json
import math
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency, trim_mean

# --- CONFIGURATION ---
CSV_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("../DATA/base_prospect.csv")
OUTPUT_ROOT = Path("../outputs/univarie/résultats_analyses")

NUMERIC_COLUMNS = [
    "effectif",
    "ca_total_FL",
    "ca_export_FK",
    "endettement",
    "evo_benefice",
    "ratio_benef",
    "evo_effectif",
    "evo_risque",
    "age",
]

CATEGORICAL_COLUMNS = [
    "code_cr",
    "dept",
    "risque",
    "type_com",
    "activite",
    "actionnaire",
    "forme_jur_simpl",
    "chgt_dir",
    "rdv",
]

POWER_LAW_COLS = {"effectif", "ca_total_FL", "ca_export_FK", "evo_benefice", "ratio_benef", "evo_effectif"}


def read_csv_robust(path: Path) -> pd.DataFrame:
    """Lit le CSV en testant les encodages français courants."""
    last_error = None
    for encoding in ("utf-8-sig", "cp1252", "latin1"):
        try:
            return pd.read_csv(path, encoding=encoding, sep=",")
        except Exception as exc:
            last_error = exc
    raise RuntimeError(f"Impossible de lire le CSV {path} : {last_error}")


def make_notebook(cells: list[dict]) -> dict:
    """Construit une structure de notebook Jupyter (nbformat 4) valide."""
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            },
        },
        "cells": cells,
    }


def md_cell(text: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.splitlines()],
    }


def code_cell(code: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in code.splitlines()],
    }


# =============================================================================
# DÉTECTION MÉTIER & STATISTIQUE
# =============================================================================

def detect_erroneous_numeric(df: pd.DataFrame, col: str) -> tuple[pd.Series, str]:
    s = df[col]
    valid = s.notna()
    if col == "effectif":
        return valid & (s <= 0), "effectif <= 0 (nul ou négatif)"
    if col == "ca_total_FL":
        return valid & (s < 0), "ca_total_FL < 0 (CA total négatif)"
    if col == "ca_export_FK":
        neg = valid & (s < 0)
        gt = valid & (s >= 0) & df["ca_total_FL"].notna() & (s > df["ca_total_FL"])
        return neg | gt, "ca_export_FK < 0 ou ca_export_FK > ca_total_FL"
    if col == "endettement":
        return valid & (s < 0), "endettement < 0 (taux négatif)"
    if col == "evo_effectif":
        return valid & (s < -1.0), "evo_effectif < -1 (baisse > 100 %, impossible)"
    if col == "age":
        return valid & (s < 0), "age < 0 (ancienneté négative)"
    if col == "evo_risque":
        return valid & ((s % 1 != 0) | (s < -10) | (s > 10)), "valeur non entière ou hors échelle"
    return pd.Series(False, index=df.index), "Aucune borne métier stricte"


def detect_erroneous_categorical(df: pd.DataFrame, col: str) -> tuple[pd.Series, str]:
    s = df[col]
    valid = s.notna()
    if col == "dept":
        return valid & ((s < 1) | (s > 95) | (s % 1 != 0)), "Code département hors [1, 95]"
    if col in ("chgt_dir", "rdv"):
        return valid & (~s.isin([0, 1])), "Valeur hors {0, 1}"
    return pd.Series(False, index=df.index), "Modalités textuelles valides"


def get_outlier_bounds_numeric(valid_s: pd.Series, col: str) -> tuple[float, float, str]:
    if col in {"effectif", "ca_total_FL", "ca_export_FK"}:
        log_s = np.log1p(valid_s)
        q1, q3 = log_s.quantile([0.25, 0.75])
        iqr = float(q3 - q1)
        return max(0.0, float(np.expm1(q1 - 1.5 * iqr))), float(np.expm1(q3 + 1.5 * iqr)), "Tukey (1,5 × IQR) sur log(1 + x)"
    if col in {"evo_benefice", "ratio_benef", "evo_effectif"}:
        q1, q3 = valid_s.quantile([0.25, 0.75])
        iqr = float(q3 - q1)
        low = float(q1 - 3.0 * iqr)
        if col == "evo_effectif":
            low = max(-1.0, low)
        return low, float(q3 + 3.0 * iqr), "Tukey sévère (3,0 × IQR)"
    if col == "evo_risque":
        p01, p99 = valid_s.quantile([0.01, 0.99])
        return float(p01), float(p99), "Centiles [P1, P99] (car IQR = 0)"
    q1, q3 = valid_s.quantile([0.25, 0.75])
    iqr = float(q3 - q1)
    return max(0.0, float(q1 - 1.5 * iqr)), float(q3 + 1.5 * iqr), "Tukey standard (1,5 × IQR)"


def cleaning_advice_numeric(col: str, n_err: int, n_na: int, n_out: int) -> str:
    if col in POWER_LAW_COLS:
        return (
            f"**Ne pas supprimer les {n_out:,} valeurs extrêmes** : `{col}` suit une **loi de puissance** "
            "(queue lourde). Retirer les extrêmes ne change pas la loi suivie et détruit l'information sur les "
            "grandes entreprises / fortes variations. **Intérêt réel du nettoyage** : corriger/isoler uniquement "
            f"les **{n_err:,} erreurs métier** (si présentes), conserver les extrêmes et travailler en **échelle $\\ln(1+x)$** "
            + (f"(+ indicatrice de manque pour les {n_na:,} `NA`)." if n_na > 0 else ".")
        )
    if col == "endettement":
        return (
            f"**Nettoyage ciblé recommandé** : il est indispensable de retirer/corriger les **{n_err:,} valeurs négatives** "
            "(erreurs comptables). En revanche, les valeurs $> 1$ (surendettement) sont réelles : un filtrage statistique "
            "n'est utile que pour des modèles linéaires sensibles aux extrêmes."
        )
    if col == "evo_risque":
        return (
            "**Nettoyage inutile sur la distribution** : variable discrète concentrée à 66,5 % en `0` (`IQR = 0`). "
            "Les valeurs `-4` à `+4` sont valides. Pour les `1 538` manquants, ajouter une indicatrice de manque et imputer par `0`."
        )
    return (
        f"**Nettoyage modéré** : `{col}` ne suit pas une loi de puissance. Aucune erreur métier détectée ; "
        f"les {n_out:,} valeurs $> 55,5$ ans sont des entreprises anciennes réelles (jusqu'à 124 ans). "
        "Un plafonnement (winsorisation) n'a d'intérêt que pour des modèles paramétriques."
    )


def cleaning_advice_categorical(col: str, n_err: int, n_na: int, n_rare: int) -> str:
    if col == "chgt_dir":
        return (
            f"**Ne pas imputer par `0` ni supprimer les {n_na:,} `NA`** : le manque est fortement structuré (MAR, 69,4 % sur les SAS) "
            "et informatif sur `rdv`. Encoder en 3 modalités : `'0'`, `'1'`, `'Non renseigné'`."
        )
    if n_na > 0:
        return (
            f"**Pas de suppression** : conserver les {n_na:,} `NA` dans une modalité dédiée (`'Non renseigné'`). "
            "Aucune erreur de domaine détectée."
        )
    if n_rare > 0:
        return (
            f"**Regroupement optionnel** : aucune erreur ni valeur manquante. Seules {n_rare} modalités très rares (< 0,1 %) "
            "peuvent être regroupées dans `'Autres'` si un modèle prédictif l'exige."
        )
    return "**Aucun nettoyage requis** : variable complète (0 `NA`) et sans anomalie de domaine."


# =============================================================================
# PROFILS PAR VARIABLE
# =============================================================================

def build_numeric_profile(df: pd.DataFrame, col: str, corr_num: pd.Series, na_cols: list[str]) -> None:
    var_dir = OUTPUT_ROOT / col
    var_dir.mkdir(parents=True, exist_ok=True)

    s = df[col]
    n_total = len(s)
    n_na = int(s.isna().sum())
    raw_s = s.dropna().astype(float)

    err_mask, err_rule = detect_erroneous_numeric(df, col)
    n_err = int(err_mask.sum())
    valid_s = s[s.notna() & (~err_mask)].astype(float)

    low, high, out_method = get_outlier_bounds_numeric(valid_s, col)
    out_mask = (valid_s < low) | (valid_s > high)
    n_out = int(out_mask.sum())
    clean_s = valid_s[~out_mask]

    dist_label = "Loi de puissance (queue lourde)" if col in POWER_LAW_COLS else "Distribution classique / discrète"

    # --- Graphique 1 : Brut vs Nettoyé ---
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.3))
    if col == "evo_risque":
        vc_raw = raw_s.astype(int).value_counts().sort_index()
        vc_clean = clean_s.astype(int).value_counts().sort_index()
        axes[0].bar(vc_raw.index.astype(str), vc_raw.values, color="#4c72b0", alpha=0.85)
        axes[1].bar(vc_clean.index.astype(str), vc_clean.values, color="#1b9e77", alpha=0.85)
    else:
        p01, p99 = raw_s.quantile([0.01, 0.99])
        axes[0].hist(raw_s[(raw_s >= p01) & (raw_s <= p99)], bins=35, color="#4c72b0", edgecolor="white", alpha=0.85)
        axes[0].axvline(raw_s.mean(), color="#d95f02", linestyle="--", label=f"Moy={raw_s.mean():.3g}")
        axes[0].axvline(raw_s.median(), color="#1b9e77", linestyle="-", label=f"Méd={raw_s.median():.3g}")
        axes[0].legend(fontsize=8)

        axes[1].hist(clean_s, bins=35, color="#1b9e77", edgecolor="white", alpha=0.85)
        axes[1].axvline(clean_s.mean(), color="#d95f02", linestyle="--", label=f"Moy={clean_s.mean():.3g}")
        axes[1].axvline(clean_s.median(), color="#2b5c8f", linestyle="-", label=f"Méd={clean_s.median():.3g}")
        axes[1].legend(fontsize=8)

    axes[0].set_title(f"{col} — Brut (n={len(raw_s):,})")
    axes[1].set_title(f"{col} — Aspect si nettoyé (n={len(clean_s):,})")
    for ax in axes:
        ax.set_ylabel("Effectif")
        ax.grid(axis="y", alpha=0.25)
    fig.suptitle(f"Profil de {col} ({dist_label})", fontweight="bold")
    fig.tight_layout()
    fig.savefig(var_dir / "profil_brut_vs_nettoye.png", dpi=150)
    plt.close(fig)

    # --- Tableau de corrélations (Spearman avec les autres numériques) ---
    top_corr = corr_num.drop(labels=[col], errors="ignore").reindex(
        corr_num.drop(labels=[col], errors="ignore").abs().sort_values(ascending=False).index
    ).head(5)

    corr_rows = "\n".join(f"| `{k}` | {v:+.3f} |" for k, v in top_corr.items())

    # --- Co-occurrence si NA > 0 ---
    na_section = f"- **Valeurs manquantes (`NA`)** : **{n_na:,}** ({n_na / n_total * 100:.2f} %)\n"
    if n_na > 0:
        m_col = df[col].isna()
        co_list = [f"`{nc}` : {(m_col & df[nc].isna()).sum() / n_na * 100:.1f} %" for nc in na_cols if nc != col]
        na_section += f"- **Co-occurrence des manques** : {', '.join(co_list)}\n"
        na_section += f"- **Impact sur `rdv`** : {df.loc[~m_col, 'rdv'].mean()*100:.2f} % si présent vs **{df.loc[m_col, 'rdv'].mean()*100:.2f} %** si manquant\n"

    advice = cleaning_advice_numeric(col, n_err, n_na, n_out)

    nb = make_notebook([
        md_cell(
            f"# Profil de la variable `{col}`\n\n"
            f"- **Type** : Numérique — **{dist_label}**\n"
            f"- **Observations** : {n_total:,} (valides : {len(raw_s):,})\n"
        ),
        md_cell(
            "## 1. Synthèse des anomalies (erronées, manquantes, aberrantes)\n\n"
            f"- **Valeurs erronées (métier)** : **{n_err:,}** ({n_err / len(raw_s) * 100:.3f} %) — *{err_rule}*\n"
            f"{na_section}"
            f"- **Valeurs aberrantes statistiques** ({out_method}) : **{n_out:,}** ({n_out / len(raw_s) * 100:.2f} %) — bornes `[{low:.3g} ; {high:.3g}]`\n"
        ),
        md_cell(
            "## 2. Comparaison Brut vs Aspect après nettoyage\n\n"
            "| Indicateur | Brut | Simulé « nettoyé » |\n"
            "| :--- | ---: | ---: |\n"
            f"| Effectif | {len(raw_s):,} | {len(clean_s):,} |\n"
            f"| Moyenne (± Éc.-type) | {raw_s.mean():.3f} (± {raw_s.std():.3f}) | {clean_s.mean():.3f} (± {clean_s.std():.3f}) |\n"
            f"| Médiane [Q1 ; Q3] | {raw_s.median():.3f} [{raw_s.quantile(0.25):.3f} ; {raw_s.quantile(0.75):.3f}] | {clean_s.median():.3f} [{clean_s.quantile(0.25):.3f} ; {clean_s.quantile(0.75):.3f}] |\n"
            f"| Moyenne tronquée 1 % | {trim_mean(raw_s, 0.01):.3f} | {trim_mean(clean_s, 0.01):.3f} |\n"
            f"| Plage `[Min ; Max]` | `[{raw_s.min():.3g} ; {raw_s.max():.3g}]` | `[{clean_s.min():.3g} ; {clean_s.max():.3g}]` |\n\n"
            "![Brut vs Nettoyé](profil_brut_vs_nettoye.png)\n"
        ),
        md_cell(
            "## 3. Corrélations principales (Spearman)\n\n"
            "| Variable corrélée | Corrélation de Spearman |\n"
            "| :--- | ---: |\n"
            f"{corr_rows}\n"
        ),
        md_cell(f"## 4. Intérêt réel d'un nettoyage\n\n{advice}\n"),
        code_cell(
            "import pandas as pd\n"
            "df = pd.read_csv('../../donnees_assurances/base_prospect.csv', encoding='cp1252')\n"
            f"df['{col}'].describe()"
        ),
    ])

    with open(var_dir / "profil.ipynb", "w", encoding="utf-8") as f:
        json.dump(nb, f, ensure_ascii=False, indent=2)


def build_categorical_profile(df: pd.DataFrame, col: str, na_cols: list[str]) -> None:
    var_dir = OUTPUT_ROOT / col
    var_dir.mkdir(parents=True, exist_ok=True)

    s = df[col]
    n_total = len(s)
    n_na = int(s.isna().sum())
    err_mask, err_rule = detect_erroneous_categorical(df, col)
    n_err = int(err_mask.sum())

    vals = s.dropna().astype(str).str.strip()
    counts = vals.value_counts()
    props = counts / len(vals)
    n_rare = int((props < 0.001).sum())

    # Graphique des fréquences (Top 15)
    fig, ax = plt.subplots(figsize=(8.5, max(3.8, min(7, 0.4 * min(15, len(counts)) + 1.5))))
    counts.head(15).sort_values().plot(kind="barh", ax=ax, color="#2b5c8f", alpha=0.88)
    ax.set_title(f"{col} — Répartition des modalités (n={len(vals):,}, {len(counts)} modalités)")
    ax.set_xlabel("Effectif")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(var_dir / "profil_frequences.png", dpi=150)
    plt.close(fig)

    # Lien avec la cible rdv (Chi² + V de Cramér)
    if col != "rdv":
        ct = pd.crosstab(vals, df.loc[vals.index, "rdv"])
        chi2, p_rdv, _, _ = chi2_contingency(ct, correction=False)
        v_rdv = math.sqrt(chi2 / len(vals)) if len(vals) > 0 else 0.0
        rdv_line = f"- **Lien avec `rdv`** : V de Cramér = **{v_rdv:.3f}** (p = {p_rdv:.2e})\n"
    else:
        rdv_line = "- **Variable cible** (`rdv = 1` : 10,33 %)\n"

    na_section = f"- **Valeurs manquantes (`NA`)** : **{n_na:,}** ({n_na / n_total * 100:.2f} %)\n"
    if n_na > 0:
        m_col = df[col].isna()
        co_list = [f"`{nc}` : {(m_col & df[nc].isna()).sum() / n_na * 100:.1f} %" for nc in na_cols if nc != col]
        na_section += f"- **Co-occurrence des manques** : {', '.join(co_list)}\n"
        na_section += f"- **Impact du manque sur `rdv`** : {df.loc[~m_col, 'rdv'].mean()*100:.2f} % si présent vs **{df.loc[m_col, 'rdv'].mean()*100:.2f} %** si manquant\n"

    advice = cleaning_advice_categorical(col, n_err, n_na, n_rare)

    nb = make_notebook([
        md_cell(
            f"# Profil de la variable `{col}`\n\n"
            f"- **Type** : Catégorielle / Code ({len(counts)} modalités distinctes)\n"
            f"- **Observations** : {n_total:,} (valides : {len(vals):,})\n"
            f"- **Mode** : `{counts.index[0]}` ({props.iloc[0]*100:.2f} %)\n"
        ),
        md_cell(
            "## 1. Synthèse des anomalies (erronées, manquantes, modalités rares)\n\n"
            f"- **Valeurs hors domaine (erronées)** : **{n_err:,}** — *{err_rule}*\n"
            f"{na_section}"
            f"- **Modalités très rares (< 0,1 %)** : **{n_rare}**\n"
            f"{rdv_line}\n"
            "![Fréquences](profil_frequences.png)\n"
        ),
        md_cell(f"## 2. Intérêt réel d'un nettoyage\n\n{advice}\n"),
        code_cell(
            "import pandas as pd\n"
            "df = pd.read_csv('../../donnees_assurances/base_prospect.csv', encoding='cp1252')\n"
            f"df['{col}'].value_counts(dropna=False)"
        ),
    ])

    with open(var_dir / "profil.ipynb", "w", encoding="utf-8") as f:
        json.dump(nb, f, ensure_ascii=False, indent=2)


def main() -> None:
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Fichier introuvable : {CSV_PATH}")

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    print(f"Lecture de {CSV_PATH}...")
    df = read_csv_robust(CSV_PATH)

    na_cols = [c for c in df.columns if df[c].isna().any()]
    corr_matrix = df[NUMERIC_COLUMNS].corr(method="spearman")

    for col in NUMERIC_COLUMNS:
        print(f"[Numérique] Génération du profil -> {OUTPUT_ROOT / col / 'profil.ipynb'}")
        build_numeric_profile(df, col, corr_matrix[col], na_cols)

    for col in CATEGORICAL_COLUMNS:
        print(f"[Catégorielle] Génération du profil -> {OUTPUT_ROOT / col / 'profil.ipynb'}")
        build_categorical_profile(df, col, na_cols)

    print(f"\nTerminé : {len(df.columns)} sous-dossiers créés dans {OUTPUT_ROOT.resolve()}")


if __name__ == "__main__":
    main()
