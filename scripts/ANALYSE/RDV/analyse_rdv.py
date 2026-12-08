"""
Analyse globale de la répartition des rendez-vous (variable cible `rdv`).

Ne modifie aucune donnée : lit `DATA/cleaned/base_prospect_nettoyee.csv` tel quel
et produit l'analyse complète dans `outputs/bivarie/RDV/` :
  - Axe financier (ca_total_FL, ca_export_FK, endettement, ratio_benef, evo_benefice)
  - Axe spatial (dept, code_cr) + classement des départements et caisses
  - Autres critères (effectif, age, activite, forme_jur_simpl, type_com, risque, evo_risque, chgt_dir, actionnaire)
  - Synthèse globale des variables les plus discriminantes (V de Cramér / Mann-Whitney)
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJECT_ROOT / "../DATA/cleaned/base_prospect_nettoyee.csv"
OUTPUT_DIR = PROJECT_ROOT / "../outputs/ANALYSE/RDV"

FINANCIAL_VARS = ["ca_total_FL", "ca_export_FK", "endettement", "ratio_benef", "evo_benefice"]
OTHER_NUM_VARS = ["effectif", "age"]
SPATIAL_VARS = ["code_cr", "dept"]
OTHER_CAT_VARS = ["activite", "forme_jur_simpl", "type_com", "risque", "evo_risque", "chgt_dir", "actionnaire"]


def cramers_v(x: pd.Series, y: pd.Series) -> tuple[float, float]:
    """Calcule le V de Cramér et la p-valeur du test du chi²."""
    ct = pd.crosstab(x, y)
    if ct.shape[0] < 2 or ct.shape[1] < 2:
        return 0.0, 1.0
    chi2, p, _, _ = stats.chi2_contingency(ct)
    n = ct.to_numpy().sum()
    min_dim = min(ct.shape) - 1
    v = float(np.sqrt(chi2 / (n * min_dim))) if n > 0 and min_dim > 0 else 0.0
    return v, float(p)


def penetration_table(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Calcule effectif, nb RDV et taux de pénétration (%) par modalité."""
    grp = df.groupby(group_col, observed=True)["rdv"].agg(
        n="count",
        nb_rdv="sum",
        taux_pct=lambda s: float(s.mean() * 100),
    ).reset_index()
    return grp.sort_values("taux_pct", ascending=False)


def analyze_numeric_by_quantiles(df: pd.DataFrame, col: str, q: int = 10) -> tuple[pd.DataFrame, float]:
    """Découpe une variable numérique en quantiles et teste la différence rdv=0 vs rdv=1."""
    sub = df[[col, "rdv"]].dropna()
    bins = pd.qcut(sub[col], q=q, duplicates="drop")
    tbl = sub.groupby(bins, observed=True)["rdv"].agg(
        n="count",
        taux_pct=lambda s: float(s.mean() * 100),
    ).reset_index()
    g0 = sub.loc[sub["rdv"] == 0, col]
    g1 = sub.loc[sub["rdv"] == 1, col]
    _, p_mw = stats.mannwhitneyu(g0, g1, alternative="two-sided")
    return tbl, float(p_mw)


def plot_numeric_panel(df: pd.DataFrame, cols: list[str], global_rate: float, title: str, out_path: Path) -> list[dict]:
    """Trace les taux de pénétration par déciles pour une liste de variables numériques."""
    n_cols = len(cols)
    fig, axes = plt.subplots(1, n_cols, figsize=(4.8 * n_cols, 4.2), sharey=True)
    if n_cols == 1:
        axes = [axes]

    summary = []
    for ax, col in zip(axes, cols):
        tbl, p_mw = analyze_numeric_by_quantiles(df, col, q=10)
        labels = [f"Q{i+1}" for i in range(len(tbl))]
        ax.plot(labels, tbl["taux_pct"], marker="o", color="#1f77b4", linewidth=2)
        ax.axhline(global_rate, color="#d62728", linestyle="--", linewidth=1.2, label=f"Moy. ({global_rate:.2f}%)")
        ax.set_title(f"{col}\n(Mann-Whitney p={p_mw:.2e})")
        ax.set_xlabel("Déciles")
        ax.grid(True, linestyle="--", alpha=0.35)
        ax.tick_params(axis="x", rotation=35)

        v_approx, _ = cramers_v(pd.qcut(df[col], q=10, duplicates="drop"), df["rdv"])
        summary.append({
            "variable": col,
            "type": "numérique",
            "taux_min_pct": round(float(tbl["taux_pct"].min()), 2),
            "taux_max_pct": round(float(tbl["taux_pct"].max()), 2),
            "cramer_v": round(v_approx, 4),
            "p_value": p_mw,
        })

    axes[0].set_ylabel("Taux de pénétration (%)")
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle(title, fontsize=13, y=1.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return summary


def plot_spatial(df: pd.DataFrame, global_rate: float) -> list[dict]:
    """Analyse spatiale par caisse régionale (code_cr) et département (dept)."""
    summary = []

    # 1. Caisse régionale
    cr_tbl = penetration_table(df, "code_cr")
    cr_tbl.to_csv(OUTPUT_DIR / "taux_penetration_code_cr.csv", index=False, encoding="utf-8-sig")
    v_cr, p_cr = cramers_v(df["code_cr"], df["rdv"])
    summary.append({
        "variable": "code_cr",
        "type": "spatial (caisse)",
        "taux_min_pct": round(float(cr_tbl["taux_pct"].min()), 2),
        "taux_max_pct": round(float(cr_tbl["taux_pct"].max()), 2),
        "cramer_v": round(v_cr, 4),
        "p_value": p_cr,
    })

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(cr_tbl["code_cr"].astype(str), cr_tbl["taux_pct"], color="#2ca02c", alpha=0.85)
    ax.axhline(global_rate, color="#d62728", linestyle="--", linewidth=1.5, label=f"Moyenne ({global_rate:.2f}%)")
    ax.set_title(f"Taux de pénétration par caisse régionale (code_cr) — V={v_cr:.3f}, p={p_cr:.2e}")
    ax.set_xlabel("Caisse régionale (code_cr)")
    ax.set_ylabel("Taux de pénétration (%)")
    ax.legend(frameon=False)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "2_axe_spatial_code_cr.png", dpi=140)
    plt.close(fig)

    # 2. Département (top 15 & bottom 15)
    dept_tbl = penetration_table(df, "dept")
    dept_tbl.to_csv(OUTPUT_DIR / "taux_penetration_dept.csv", index=False, encoding="utf-8-sig")
    v_dept, p_dept = cramers_v(df["dept"], df["rdv"])
    summary.append({
        "variable": "dept",
        "type": "spatial (département)",
        "taux_min_pct": round(float(dept_tbl["taux_pct"].min()), 2),
        "taux_max_pct": round(float(dept_tbl["taux_pct"].max()), 2),
        "cramer_v": round(v_dept, 4),
        "p_value": p_dept,
    })

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    top15 = dept_tbl.head(15)
    bot15 = dept_tbl.tail(15).sort_values("taux_pct", ascending=True)
    axes[0].barh(top15["dept"].astype(str), top15["taux_pct"], color="#1f77b4")
    axes[0].axvline(global_rate, color="#d62728", linestyle="--", linewidth=1.2)
    axes[0].set_title("Top 15 départements")
    axes[0].set_xlabel("Taux de pénétration (%)")
    axes[0].invert_yaxis()

    axes[1].barh(bot15["dept"].astype(str), bot15["taux_pct"], color="#ff7f0e")
    axes[1].axvline(global_rate, color="#d62728", linestyle="--", linewidth=1.2)
    axes[1].set_title("15 départements les plus faibles")
    axes[1].set_xlabel("Taux de pénétration (%)")
    axes[1].invert_yaxis()

    fig.suptitle(f"Taux de pénétration par département (dept) — V={v_dept:.3f}, p={p_dept:.2e}", y=1.02)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "2_axe_spatial_dept_top_bottom.png", dpi=140, bbox_inches="tight")
    plt.close(fig)

    return summary


def plot_categoricals(df: pd.DataFrame, cols: list[str], global_rate: float, out_path: Path) -> list[dict]:
    """Trace le taux de pénétration pour chaque variable catégorielle."""
    n = len(cols)
    n_rows = int(np.ceil(n / 3))
    fig, axes = plt.subplots(n_rows, 3, figsize=(15, 4.2 * n_rows))
    axes_flat = axes.flatten()

    summary = []
    for ax, col in zip(axes_flat, cols):
        tbl = penetration_table(df, col).head(10)
        v_c, p_c = cramers_v(df[col], df["rdv"])
        ax.bar(tbl[col].astype(str), tbl["taux_pct"], color="#9467bd", alpha=0.85)
        ax.axhline(global_rate, color="#d62728", linestyle="--", linewidth=1.2)
        ax.set_title(f"{col} (V={v_c:.3f}, p={p_c:.1e})")
        ax.set_ylabel("Taux (%)")
        ax.tick_params(axis="x", rotation=35)
        ax.grid(axis="y", linestyle="--", alpha=0.35)

        summary.append({
            "variable": col,
            "type": "catégorielle",
            "taux_min_pct": round(float(tbl["taux_pct"].min()), 2),
            "taux_max_pct": round(float(tbl["taux_pct"].max()), 2),
            "cramer_v": round(v_c, 4),
            "p_value": p_c,
        })

    for ax in axes_flat[n:]:
        ax.axis("off")

    fig.suptitle("Axe autres critères — Variables catégorielles (top 10 modalités)", fontsize=13, y=1.01)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return summary


def main() -> None:
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Fichier introuvable : {CSV_PATH}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CSV_PATH)

    n_total = len(df)
    nb_rdv = int(df["rdv"].sum())
    global_rate = float(df["rdv"].mean() * 100)

    all_summary = []
    all_summary += plot_numeric_panel(
        df, FINANCIAL_VARS, global_rate,
        "Axe financier — Taux de pénétration par déciles",
        OUTPUT_DIR / "1_axe_financier.png",
    )
    all_summary += plot_spatial(df, global_rate)
    all_summary += plot_numeric_panel(
        df, OTHER_NUM_VARS, global_rate,
        "Axe autres critères — Effectif et Âge par déciles",
        OUTPUT_DIR / "3_axe_autres_effectif_age.png",
    )
    all_summary += plot_categoricals(
        df, OTHER_CAT_VARS, global_rate,
        OUTPUT_DIR / "3_axe_autres_categorielles.png",
    )

    sum_df = pd.DataFrame(all_summary).sort_values("cramer_v", ascending=False)
    sum_df.to_csv(OUTPUT_DIR / "synthese_variables_rdv.csv", index=False, encoding="utf-8-sig")

    top_lines = [
        f"- `{r['variable']}` ({r['type']}) : V de Cramér = `{r['cramer_v']:.4f}`, taux de `{r['taux_min_pct']} %` à `{r['taux_max_pct']} %`"
        for _, r in sum_df.head(8).iterrows()
    ]
    with open(OUTPUT_DIR / "rapport_rdv.md", "w", encoding="utf-8") as f:
        f.write(
            "# Analyse globale des rendez-vous (`rdv`)\n\n"
            f"- **Base** : `{CSV_PATH.name}` ({n_total:,} prospects)\n"
            f"- **Rendez-vous obtenus** : {nb_rdv:,} (**{global_rate:.2f} %**)\n\n"
            "## Variables les plus discriminantes (V de Cramér)\n\n"
            + "\n".join(top_lines) + "\n\n"
            "## Visualisations générées\n\n"
            "- `1_axe_financier.png`\n"
            "- `2_axe_spatial_code_cr.png`\n"
            "- `2_axe_spatial_dept_top_bottom.png`\n"
            "- `3_axe_autres_effectif_age.png`\n"
            "- `3_axe_autres_categorielles.png`\n"
        )

    print(f"Analyse RDV terminée ({nb_rdv:,} / {n_total:,} = {global_rate:.2f} %) -> {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
