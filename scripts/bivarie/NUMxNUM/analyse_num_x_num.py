"""
Analyse bivariée NUM x NUM sur la base nettoyée (DATA/cleaned/base_prospect_nettoyee.csv).

Analyse toutes les paires des 8 variables numériques :
  - Corrélations de Pearson (linéaire), Spearman (monotone) et Kendall (concordance)
  - Graphique par paire : outputs/bivarie/NUMxNUM/<var1>_vs_<var2>/graphe.png
  - Notebook par paire  : outputs/bivarie/NUMxNUM/<var1>_vs_<var2>/profil.ipynb
  - Synthèse globale    : synthese_num_x_num.csv, matrices de corrélation (.png) et rapport_num_x_num.md
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

CSV_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("../../../DATA/cleaned/base_prospect_nettoyee.csv")
OUTPUT_ROOT = Path("../../outputs/bivarie/NUMxNUM")

NUMERIC_VARS = [
    "effectif",
    "ca_total_FL",
    "ca_export_FK",
    "endettement",
    "evo_benefice",
    "ratio_benef",
    "evo_effectif",
    "age",
]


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


def interpret_correlation(
    v1: str,
    v2: str,
    pearson_r: float,
    pearson_p: float,
    spearman_r: float,
    spearman_p: float,
    kendall_t: float,
    kendall_p: float,
) -> str:
    abs_rho = abs(spearman_r)
    if spearman_p >= 0.05 and pearson_p >= 0.05:
        synth = (
            f"Aucune liaison linéaire ou monotone significative n'est détectée entre `{v1}` et `{v2}` "
            "(p ≥ 0,05) : les deux variables évoluent de manière quasi indépendante."
        )
    else:
        direction = (
            f"évoluent dans le **même sens** (quand `{v1}` augmente, `{v2}` tend à augmenter)"
            if spearman_r > 0
            else f"évoluent en **sens opposé** (quand `{v1}` augmente, `{v2}` tend à diminuer)"
        )
        if abs_rho < 0.1:
            force = "négligeable"
        elif abs_rho < 0.3:
            force = "faible"
        elif abs_rho < 0.5:
            force = "modérée"
        else:
            force = "forte"
        synth = f"Liaison monotone **{force}** : `{v1}` et `{v2}` {direction}."

    ecart = abs(spearman_r - pearson_r)
    if ecart > 0.15:
        forme = (
            f"L'écart important entre Spearman (`ρ = {spearman_r:.3f}`) et Pearson (`r = {pearson_r:.3f}`) "
            "indique une relation **non linéaire** ou fortement influencée par des valeurs extrêmes (queues lourdes)."
        )
    else:
        forme = (
            f"La cohérence entre Pearson (`r = {pearson_r:.3f}`) et Spearman (`ρ = {spearman_r:.3f}`) "
            "montre que la relation reste globalement stable, sans distorsion majeure due aux extrêmes."
        )

    return (
        f"{synth}\n\n"
        f"- **Pearson (`r = {pearson_r:.3f}`, p = `{pearson_p:.2e}`)** : mesure la relation **linéaire** "
        "(sensible aux valeurs extrêmes).\n"
        f"- **Spearman (`ρ = {spearman_r:.3f}`, p = `{spearman_p:.2e}`)** : mesure la relation **monotone** "
        "sur les rangs (robuste aux queues lourdes).\n"
        f"- **Kendall (`τ = {kendall_t:.3f}`, p = `{kendall_p:.2e}`)** : mesure la **concordance** des paires "
        "(indicateur plus conservateur).\n\n"
        f"{forme}"
    )


def plot_pair(df_pair: pd.DataFrame, v1: str, v2: str, pearson_r: float, spearman_r: float, kendall_t: float, out_path: Path) -> None:
    sample = df_pair.sample(n=min(len(df_pair), 15000), random_state=42)
    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    ax.scatter(sample[v1], sample[v2], s=8, alpha=0.25, color="#1f77b4", edgecolors="none")

    ax.set_xlabel(v1)
    ax.set_ylabel(v2)
    ax.set_title(
        f"{v1} vs {v2}\n"
        f"Pearson r = {pearson_r:.3f} | Spearman ρ = {spearman_r:.3f} | Kendall τ = {kendall_t:.3f}"
    )
    ax.grid(True, linestyle="--", alpha=0.35)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)


def write_pair_notebook(
    v1: str,
    v2: str,
    n_valid: int,
    pearson_r: float,
    pearson_p: float,
    spearman_r: float,
    spearman_p: float,
    kendall_t: float,
    kendall_p: float,
    out_path: Path,
) -> None:
    interp = interpret_correlation(
        v1, v2, pearson_r, pearson_p, spearman_r, spearman_p, kendall_t, kendall_p
    )
    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "cells": [
            md_cell(f"# Analyse bivariée (NUM × NUM) : `{v1}` vs `{v2}`"),
            md_cell(
                "## 1. Indicateurs statistiques\n\n"
                f"- **Observations valides** : {n_valid:,}\n"
                f"- **Corrélation de Pearson (linéaire)** : `r = {pearson_r:.4f}` (p = `{pearson_p:.2e}`)\n"
                f"- **Corrélation de Spearman (monotone)** : `ρ = {spearman_r:.4f}` (p = `{spearman_p:.2e}`)\n"
                f"- **Corrélation de Kendall (concordance)** : `τ = {kendall_t:.4f}` (p = `{kendall_p:.2e}`)\n"
            ),
            md_cell(f"## 2. Visualisation\n\n![{v1} vs {v2}](graphe.png)\n"),
            md_cell(f"## 3. Interprétation\n\n{interp}\n"),
            code_cell(
                "import pandas as pd\n"
                "df = pd.read_csv('../../../DATA/cleaned/base_prospect_nettoyee.csv')\n"
                f"df[['{v1}', '{v2}']].describe()\n"
            ),
        ],
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, ensure_ascii=False, indent=2)


def plot_corr_matrix(corr_df: pd.DataFrame, title: str, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.5, 7))
    im = ax.imshow(corr_df.to_numpy(), cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr_df.columns)))
    ax.set_yticks(range(len(corr_df.index)))
    ax.set_xticklabels(corr_df.columns, rotation=40, ha="right")
    ax.set_yticklabels(corr_df.index)
    for i in range(len(corr_df.index)):
        for j in range(len(corr_df.columns)):
            val = corr_df.iloc[i, j]
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", color="black", fontsize=8.5)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main() -> None:
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Fichier introuvable : {CSV_PATH}")

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CSV_PATH)
    cols = [c for c in NUMERIC_VARS if c in df.columns]

    results = []
    for v1, v2 in itertools.combinations(cols, 2):
        df_pair = df[[v1, v2]].dropna()
        n_valid = len(df_pair)
        pearson_r, pearson_p = stats.pearsonr(df_pair[v1], df_pair[v2])
        spearman_r, spearman_p = stats.spearmanr(df_pair[v1], df_pair[v2])
        sub_k = df_pair.sample(n=min(n_valid, 15000), random_state=42)
        kendall_t, kendall_p = stats.kendalltau(sub_k[v1], sub_k[v2])

        pair_dir = OUTPUT_ROOT / f"{v1}_vs_{v2}"
        pair_dir.mkdir(parents=True, exist_ok=True)

        plot_pair(df_pair, v1, v2, float(pearson_r), float(spearman_r), float(kendall_t), pair_dir / "graphe.png")
        write_pair_notebook(
            v1, v2, n_valid, float(pearson_r), float(pearson_p),
            float(spearman_r), float(spearman_p), float(kendall_t), float(kendall_p), pair_dir / "profil.ipynb"
        )

        results.append({
            "var_1": v1,
            "var_2": v2,
            "n_valide": n_valid,
            "pearson_r": round(float(pearson_r), 4),
            "pearson_p": float(pearson_p),
            "spearman_rho": round(float(spearman_r), 4),
            "spearman_p": float(spearman_p),
            "kendall_tau": round(float(kendall_t), 4),
            "kendall_p": float(kendall_p),
        })

    res_df = pd.DataFrame(results).sort_values("spearman_rho", key=lambda s: s.abs(), ascending=False)
    res_df.to_csv(OUTPUT_ROOT / "synthese_num_x_num.csv", index=False, encoding="utf-8-sig")

    plot_corr_matrix(df[cols].corr(method="spearman"), "Matrice de corrélation — Spearman (ρ)", OUTPUT_ROOT / "matrice_correlations_spearman.png")
    plot_corr_matrix(df[cols].corr(method="pearson"), "Matrice de corrélation — Pearson (r)", OUTPUT_ROOT / "matrice_correlations_pearson.png")
    plot_corr_matrix(df[cols].sample(n=min(len(df), 15000), random_state=42).corr(method="kendall"), "Matrice de corrélation — Kendall (τ)", OUTPUT_ROOT / "matrice_correlations_kendall.png")

    top_lines = [
        f"- `{r['var_1']}` vs `{r['var_2']}` : Spearman ρ = `{r['spearman_rho']:.3f}`, Pearson r = `{r['pearson_r']:.3f}`, Kendall τ = `{r['kendall_tau']:.3f}`"
        for _, r in res_df.head(10).iterrows()
    ]
    with open(OUTPUT_ROOT / "rapport_num_x_num.md", "w", encoding="utf-8") as f:
        f.write(
            "# Analyse bivariée NUM × NUM\n\n"
            f"- **Source** : `{CSV_PATH}`\n"
            f"- **Variables analysées ({len(cols)})** : {', '.join(f'`{c}`' for c in cols)}\n"
            f"- **Paires analysées** : {len(results)}\n\n"
            "## Top 10 des corrélations (Spearman |ρ|)\n\n"
            + "\n".join(top_lines) + "\n"
        )

    print(f"Terminé : {len(results)} paires analysées dans {OUTPUT_ROOT.resolve()}")


if __name__ == "__main__":
    main()
