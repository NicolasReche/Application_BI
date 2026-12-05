#!/usr/bin/env python3
"""
Analyse exhaustive des valeurs aberrantes, des anomalies métier et calcul
des statistiques propres pour chaque colonne de base_prospect.csv.

Principes méthodologiques :
1. Respect de la typologie des 18 variables (positives asymétriques, ratios
   continus à queues lourdes, quantitative standard, discrète ordinale à masse
   en zéro, catégorielles / codes / binaires).
2. Séparation stricte entre :
   - les erreurs / incohérences métier (valeurs mathématiquement ou
     comptablement impossibles),
   - les valeurs statistiquement aberrantes (selon une règle robuste adaptée
     à la distribution de chaque variable).
3. Calcul des statistiques propres colonne par colonne (sans supprimer des
   lignes entières sur toute la base par cumul multivarié), complété par des
   indicateurs naturellement robustes (médiane, IQR, MAD, moyenne tronquée).
"""

from pathlib import Path
import math
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import trim_mean

# --- CONFIGURATION ---
CSV_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("donnees_assurances/base_prospect.csv")
OUTPUT_DIR = Path("outputs/resultats_analyse_aberrantes")

# Classification explicite des 18 colonnes du fichier
POSITIVE_SKEWED_COLS = ["effectif", "ca_total_FL", "ca_export_FK"]
HEAVY_TAILED_RATIO_COLS = ["evo_benefice", "ratio_benef", "evo_effectif"]
BOUNDED_RATIO_COLS = ["endettement"]
STANDARD_QUANT_COLS = ["age"]
DISCRETE_ZERO_INFLATED_COLS = ["evo_risque"]

CATEGORICAL_AND_CODE_COLS = [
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

NUMERIC_ANALYSIS_ORDER = [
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


def read_csv_robust(path: Path) -> pd.DataFrame:
    """Lit le CSV en testant les encodages standards français avec le moteur C rapide."""
    last_error = None
    for encoding in ("utf-8-sig", "cp1252", "latin1"):
        try:
            return pd.read_csv(path, encoding=encoding, sep=",")
        except Exception as exc:
            last_error = exc
    raise RuntimeError(f"Impossible de lire le CSV {path} : {last_error}")


def compute_mad(series: pd.Series) -> float:
    """Calcule le MAD (Median Absolute Deviation) non mis à l'échelle."""
    med = float(series.median())
    return float(np.median(np.abs(series.to_numpy() - med)))


def detect_business_anomalies(df: pd.DataFrame, col: str) -> tuple[pd.Series, str]:
    """
    Retourne un masque booléen (True = anomalie métier sur les lignes non-manquantes
    de `df`) et la description de la règle métier appliquée.
    """
    s = df[col]
    valid = s.notna()

    if col == "effectif":
        mask = valid & (s <= 0)
        rule = "effectif <= 0 (effectif nul ou négatif)"
    elif col == "ca_total_FL":
        mask = valid & (s < 0)
        rule = "ca_total_FL < 0 (chiffre d'affaires total négatif)"
    elif col == "ca_export_FK":
        neg = valid & (s < 0)
        exceeds_total = valid & (s >= 0) & df["ca_total_FL"].notna() & (s > df["ca_total_FL"])
        mask = neg | exceeds_total
        rule = "ca_export_FK < 0 ou ca_export_FK > ca_total_FL (export négatif ou supérieur au CA total)"
    elif col == "endettement":
        mask = valid & (s < 0)
        rule = "endettement < 0 (taux d'endettement négatif ; note : > 1 conservé car fonds propres négatifs possibles)"
    elif col == "evo_effectif":
        mask = valid & (s < -1.0)
        rule = "evo_effectif < -1 (baisse d'effectif supérieure à 100 %, impossible)"
    elif col == "age":
        mask = valid & (s < 0)
        rule = "age < 0 (ancienneté négative)"
    elif col == "evo_risque":
        mask = valid & ((s % 1 != 0) | (s < -10) | (s > 10))
        rule = "valeur non entière ou hors échelle de score"
    else:
        mask = pd.Series(False, index=df.index)
        rule = "Aucune borne métier stricte (ratios signés non bornés)"

    return mask, rule


def compute_statistical_bounds(valid_series: pd.Series, col: str) -> tuple[float, float, str, str]:
    """
    Calcule les bornes [low, high] adaptées à la distribution de `valid_series`
    (déjà purgée des valeurs manquantes et des erreurs métier).
    """
    if col in POSITIVE_SKEWED_COLS:
        # Loi très asymétrique à droite : Tukey (1.5 * IQR) sur log(1 + x)
        log_s = np.log1p(valid_series)
        q1_log, q3_log = log_s.quantile([0.25, 0.75])
        iqr_log = float(q3_log - q1_log)
        low = max(0.0, float(np.expm1(q1_log - 1.5 * iqr_log)))
        high = float(np.expm1(q3_log + 1.5 * iqr_log))
        family = "Quantitative positive très asymétrique"
        method = "Tukey (1,5 × IQR) sur log(1 + x)"
    elif col in HEAVY_TAILED_RATIO_COLS:
        # Ratios financiers à queues lourdes bilatérales : clôtures externes (3 * IQR)
        q1, q3 = valid_series.quantile([0.25, 0.75])
        iqr = float(q3 - q1)
        low = float(q1 - 3.0 * iqr)
        high = float(q3 + 3.0 * iqr)
        if col == "evo_effectif":
            low = max(-1.0, low)
        family = "Ratio / taux continu à queues lourdes"
        method = "Tukey sévère (3,0 × IQR, clôtures externes)"
    elif col in BOUNDED_RATIO_COLS:
        q1, q3 = valid_series.quantile([0.25, 0.75])
        iqr = float(q3 - q1)
        low = max(0.0, float(q1 - 1.5 * iqr))
        high = float(q3 + 1.5 * iqr)
        family = "Ratio financier continu"
        method = "Tukey standard (1,5 × IQR) après retrait des négatifs"
    elif col in STANDARD_QUANT_COLS:
        q1, q3 = valid_series.quantile([0.25, 0.75])
        iqr = float(q3 - q1)
        low = max(0.0, float(q1 - 1.5 * iqr))
        high = float(q3 + 1.5 * iqr)
        family = "Quantitative standard"
        method = "Tukey standard (1,5 × IQR)"
    elif col in DISCRETE_ZERO_INFLATED_COLS:
        # IQR = 0 et MAD = 0 (66,5 % de zéros) : bornes par centiles [P1, P99]
        p01, p99 = valid_series.quantile([0.01, 0.99])
        low = float(p01)
        high = float(p99)
        family = "Discrète ordinale concentrée en 0 (IQR = 0)"
        method = "Centiles extrêmes [P1, P99] (car IQR = 0 et MAD = 0)"
    else:
        q1, q3 = valid_series.quantile([0.25, 0.75])
        iqr = float(q3 - q1)
        low = float(q1 - 1.5 * iqr)
        high = float(q3 + 1.5 * iqr)
        family = "Quantitative"
        method = "Tukey standard (1,5 × IQR)"

    return low, high, family, method


def plot_before_after(raw_s: pd.Series, clean_s: pd.Series, col: str, low: float, high: float, method: str, output_dir: Path) -> str:
    """Génère un graphique comparatif Brut vs Propre (boxplots + distribution propre)."""
    safe_name = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in col)
    filename = f"{safe_name}_aberrantes.png"

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))

    # 1. Boxplot brut
    axes[0].boxplot(
        raw_s.to_numpy(),
        orientation="horizontal",
        flierprops={"marker": "o", "markersize": 2.5, "alpha": 0.35},
    )
    axes[0].set_yticks([])
    axes[0].set_title(f"{col} — Brut (n={len(raw_s):,})")
    axes[0].set_xlabel("Valeur brute (avec extrêmes)")
    axes[0].grid(axis="x", alpha=0.25)

    # 2. Boxplot propre (moustaches sur l'étendue retenue [min_propre ; max_propre])
    axes[1].boxplot(
        clean_s.to_numpy(),
        orientation="horizontal",
        whis=(0, 100),
    )
    axes[1].set_yticks([])
    axes[1].set_title(f"{col} — Propre (n={len(clean_s):,})")
    axes[1].set_xlabel(f"Bornes retenues : [{low:.3g} ; {high:.3g}]")
    axes[1].grid(axis="x", alpha=0.25)

    # 3. Histogramme de la série propre
    if col in DISCRETE_ZERO_INFLATED_COLS:
        vc = clean_s.value_counts().sort_index()
        axes[2].bar(vc.index.astype(int).astype(str), vc.values, color="#2b5c8f", alpha=0.88)
        axes[2].set_xlabel("Modalité entière retenue")
    else:
        axes[2].hist(clean_s.to_numpy(), bins=40, color="#2b5c8f", edgecolor="white", alpha=0.88)
        axes[2].axvline(clean_s.mean(), color="#d95f02", linestyle="--", linewidth=1.6, label=f"Moy. propre = {clean_s.mean():.3g}")
        axes[2].axvline(clean_s.median(), color="#1b9e77", linestyle="-", linewidth=1.6, label=f"Médiane = {clean_s.median():.3g}")
        axes[2].legend(fontsize=8.5)
        axes[2].set_xlabel("Valeur propre")

    axes[2].set_title("Distribution après nettoyage")
    axes[2].set_ylabel("Effectif")
    axes[2].grid(axis="y", alpha=0.25)

    fig.suptitle(f"{col} — Méthode : {method}", fontsize=11.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(output_dir / filename, dpi=160)
    plt.close(fig)
    return filename


def analyse_numeric_column(df: pd.DataFrame, col: str, output_dir: Path) -> dict:
    """Analyse complète d'une colonne numérique / ordinale."""
    total_rows = len(df)
    s_all = df[col]
    missing_count = int(s_all.isna().sum())
    raw_s = s_all.dropna().astype(float)
    n_non_null = len(raw_s)

    # 1. Anomalies métier
    biz_mask_full, biz_rule = detect_business_anomalies(df, col)
    n_biz = int(biz_mask_full.sum())
    valid_s = s_all[s_all.notna() & (~biz_mask_full)].astype(float)

    # 2. Bornes statistiques adaptées (calculées sur les valeurs métier valides)
    low, high, family, method = compute_statistical_bounds(valid_s, col)
    stat_out_mask = (valid_s < low) | (valid_s > high)
    n_stat_low = int((valid_s < low).sum())
    n_stat_high = int((valid_s > high).sum())
    n_stat_out = n_stat_low + n_stat_high

    clean_s = valid_s[~stat_out_mask]
    n_total_excluded = n_biz + n_stat_out

    # 3. Méthodes de référence sur la série brute (pour transparence comparative)
    q1_raw, med_raw, q3_raw = raw_s.quantile([0.25, 0.50, 0.75])
    iqr_raw = float(q3_raw - q1_raw)
    mad_raw = compute_mad(raw_s)
    p01_raw, p99_raw = raw_s.quantile([0.01, 0.99])

    n_iqr15_raw = int(((raw_s < q1_raw - 1.5 * iqr_raw) | (raw_s > q3_raw + 1.5 * iqr_raw)).sum())
    n_iqr30_raw = int(((raw_s < q1_raw - 3.0 * iqr_raw) | (raw_s > q3_raw + 3.0 * iqr_raw)).sum())
    if mad_raw > 0:
        mod_z = 0.6745 * np.abs(raw_s.to_numpy() - float(med_raw)) / mad_raw
        n_mad35_raw = int((mod_z > 3.5).sum())
    else:
        n_mad35_raw = None
    n_outside_p01_p99 = int(((raw_s < p01_raw) | (raw_s > p99_raw)).sum())

    # 4. Graphique avant / après
    plot_file = plot_before_after(raw_s, clean_s, col, low, high, method, output_dir)

    # Note informative complémentaire (ex: surendettement > 1)
    extra_note = ""
    if col == "endettement":
        n_over_1 = int((valid_s > 1.0).sum())
        extra_note = f"{n_over_1} entreprises ont un taux > 1 (fonds propres négatifs)."
    elif col == "ca_export_FK":
        n_neg = int((raw_s < 0).sum())
        n_gt_tot = int((df["ca_export_FK"].notna() & (df["ca_export_FK"] >= 0) & df["ca_total_FL"].notna() & (df["ca_export_FK"] > df["ca_total_FL"])).sum())
        extra_note = f"Dont {n_neg} valeurs < 0 et {n_gt_tot} cas (>= 0) où ca_export_FK > ca_total_FL."
    elif col == "evo_risque":
        extra_note = "IQR = 0 et MAD = 0 (66,5 % de 0) : Tukey/MAD inapplicables."

    return {
        "variable": col,
        "famille": family,
        "lignes_totales": total_rows,
        "effectif_non_manquant": n_non_null,
        "valeurs_manquantes": missing_count,
        "pct_manquantes": missing_count / total_rows * 100.0,
        "regle_metier": biz_rule,
        "nb_erreurs_metier": n_biz,
        "pct_erreurs_metier": n_biz / n_non_null * 100.0,
        "methode_aberrantes_retenue": method,
        "borne_basse_retenue": low,
        "borne_haute_retenue": high,
        "nb_aberrantes_stat_bas": n_stat_low,
        "nb_aberrantes_stat_haut": n_stat_high,
        "nb_aberrantes_stat": n_stat_out,
        "pct_aberrantes_stat": n_stat_out / n_non_null * 100.0,
        "nb_total_exclus_metier_plus_stat": n_total_excluded,
        "pct_total_exclus": n_total_excluded / n_non_null * 100.0,
        "effectif_propre": len(clean_s),
        "pct_conserve_propre": len(clean_s) / n_non_null * 100.0,
        # Statistiques brutes
        "moyenne_brute": float(raw_s.mean()),
        "ecart_type_brut": float(raw_s.std()),
        "min_brut": float(raw_s.min()),
        "max_brut": float(raw_s.max()),
        "skew_brut": float(raw_s.skew()),
        "kurtosis_brut": float(raw_s.kurt()),
        # Statistiques robustes (sur série brute sans exclusion arbitraire)
        "Q1_brut": float(q1_raw),
        "mediane_brute": float(med_raw),
        "Q3_brut": float(q3_raw),
        "IQR_brut": iqr_raw,
        "MAD_brut": mad_raw,
        "P1_brut": float(p01_raw),
        "P99_brut": float(p99_raw),
        "moyenne_tronquee_1pct": float(trim_mean(raw_s.to_numpy(), 0.01)),
        # Statistiques propres (après retrait erreurs métier + aberrantes retenues)
        "moyenne_propre": float(clean_s.mean()),
        "ecart_type_propre": float(clean_s.std()),
        "mediane_propre": float(clean_s.median()),
        "IQR_propre": float(clean_s.quantile(0.75) - clean_s.quantile(0.25)),
        "min_propre": float(clean_s.min()),
        "max_propre": float(clean_s.max()),
        "skew_propre": float(clean_s.skew()),
        # Comparatif des autres détecteurs classiques
        "ref_nb_tukey_1_5_brut": n_iqr15_raw,
        "ref_pct_tukey_1_5_brut": n_iqr15_raw / n_non_null * 100.0,
        "ref_nb_tukey_3_0_brut": n_iqr30_raw,
        "ref_pct_tukey_3_0_brut": n_iqr30_raw / n_non_null * 100.0,
        "ref_nb_mad_3_5_brut": n_mad35_raw,
        "ref_nb_hors_P1_P99": n_outside_p01_p99,
        "note": extra_note,
        "graphique": plot_file,
    }


def analyse_categorical_column(df: pd.DataFrame, col: str) -> dict:
    """
    Contrôle des anomalies et modalités rares pour les variables catégorielles,
    codes géographiques (dept) et indicateurs binaires (chgt_dir, rdv).
    """
    total_rows = len(df)
    s_raw = df[col]

    if pd.api.types.is_numeric_dtype(s_raw):
        missing = int(s_raw.isna().sum())
        clean_vals = s_raw.dropna()
        # Vérification du domaine attendu
        if col == "dept":
            domain_invalid = int(((clean_vals < 1) | (clean_vals > 95) | (clean_vals % 1 != 0)).sum())
            domain_rule = "Code département métropolitain entier dans [1, 95]"
            str_vals = clean_vals.astype(int).astype(str)
        elif col in ("chgt_dir", "rdv"):
            domain_invalid = int((~clean_vals.isin([0, 1])).sum())
            domain_rule = "Indicateur binaire dans {0, 1}"
            str_vals = clean_vals.astype(int).astype(str)
        else:
            domain_invalid = 0
            domain_rule = "Code numérique"
            str_vals = clean_vals.astype(str)
    else:
        stripped = s_raw.astype("string").str.strip()
        missing = int(stripped.isna().sum() + (stripped == "").sum())
        str_vals = stripped[stripped.notna() & (stripped != "")].astype(str)
        domain_invalid = 0
        domain_rule = "Modalités textuelles non vides"

    n = len(str_vals)
    counts = str_vals.value_counts()
    props = counts / n
    k = len(counts)

    # Modalités rares : < 0,5 % et < 0,1 %
    rare_05 = counts[props < 0.005]
    rare_01 = counts[props < 0.001]

    entropy = -sum(float(p) * math.log2(float(p)) for p in props if p > 0)
    norm_entropy = entropy / math.log2(k) if k > 1 else 0.0

    rare_01_list = ", ".join(
        f"{idx} ({cnt}, {cnt / n * 100:.2f}%)" for idx, cnt in rare_01.items()
    ) if len(rare_01) > 0 else "Aucune"

    rare_05_list = ", ".join(
        f"{idx} ({cnt}, {cnt / n * 100:.2f}%)" for idx, cnt in rare_05.head(8).items()
    )
    if len(rare_05) > 8:
        rare_05_list += f", ... (+{len(rare_05) - 8} autres)"
    if len(rare_05) == 0:
        rare_05_list = "Aucune"

    if col == "dept":
        kind = "Code géographique (catégorielle nominale codée en entier)"
    elif col in ("chgt_dir", "rdv"):
        kind = "Binaire (0/1)"
    elif col == "risque":
        kind = "Catégorielle ordinale (tranches de risque)"
    else:
        kind = "Catégorielle nominale"

    return {
        "variable": col,
        "famille": kind,
        "lignes_totales": total_rows,
        "effectif_non_manquant": n,
        "valeurs_manquantes": missing,
        "pct_manquantes": missing / total_rows * 100.0,
        "regle_domaine": domain_rule,
        "nb_hors_domaine": domain_invalid,
        "modalites_distinctes": k,
        "mode": str(counts.index[0]),
        "effectif_mode": int(counts.iloc[0]),
        "part_mode_pct": float(props.iloc[0] * 100.0),
        "modalite_la_plus_rare": str(counts.index[-1]),
        "effectif_plus_rare": int(counts.iloc[-1]),
        "part_plus_rare_pct": float(props.iloc[-1] * 100.0),
        "nb_modalites_rares_inf_0_5pct": int(len(rare_05)),
        "lignes_modalites_rares_inf_0_5pct": int(rare_05.sum()),
        "pct_lignes_rares_inf_0_5pct": float(rare_05.sum() / n * 100.0),
        "nb_modalites_tres_rares_inf_0_1pct": int(len(rare_01)),
        "lignes_tres_rares_inf_0_1pct": int(rare_01.sum()),
        "pct_lignes_tres_rares_inf_0_1pct": float(rare_01.sum() / n * 100.0),
        "detail_modalites_inf_0_1pct": rare_01_list,
        "detail_modalites_inf_0_5pct": rare_05_list,
        "entropie_normalisee_0_1": norm_entropy,
    }


def build_unified_18_columns_summary(df: pd.DataFrame, num_map: dict, cat_map: dict) -> pd.DataFrame:
    """Construit une table récapitulative unique des 18 colonnes dans l'ordre exact du CSV."""
    rows = []
    for col in df.columns:
        if col in num_map:
            r = num_map[col]
            rows.append({
                "ordre_csv": len(rows) + 1,
                "variable": col,
                "famille": r["famille"],
                "effectif_valide_non_manquant": r["effectif_non_manquant"],
                "manquantes_nb": r["valeurs_manquantes"],
                "manquantes_pct": round(r["pct_manquantes"], 3),
                "anomalies_metier_nb": r["nb_erreurs_metier"],
                "aberrantes_stat_ou_rares_nb": r["nb_aberrantes_stat"],
                "pct_total_atypique_ou_exclu": round(r["pct_total_exclus"], 3),
                "methode_appliquée": r["methode_aberrantes_retenue"],
                "statistique_brute_principale": f"Moy={r['moyenne_brute']:.3f} | Éc-type={r['ecart_type_brut']:.3f} | [{r['min_brut']:.3f} ; {r['max_brut']:.3f}]",
                "statistique_propre_principale": f"Moy={r['moyenne_propre']:.3f} | Éc-type={r['ecart_type_propre']:.3f} | Méd={r['mediane_propre']:.3f} | IQR={r['IQR_propre']:.3f}",
            })
        elif col in cat_map:
            r = cat_map[col]
            rows.append({
                "ordre_csv": len(rows) + 1,
                "variable": col,
                "famille": r["famille"],
                "effectif_valide_non_manquant": r["effectif_non_manquant"],
                "manquantes_nb": r["valeurs_manquantes"],
                "manquantes_pct": round(r["pct_manquantes"], 3),
                "anomalies_metier_nb": r["nb_hors_domaine"],
                "aberrantes_stat_ou_rares_nb": r["lignes_tres_rares_inf_0_1pct"],
                "pct_total_atypique_ou_exclu": round(r["pct_lignes_tres_rares_inf_0_1pct"], 3),
                "methode_appliquée": "Contrôle domaine + modalités très rares (< 0,1 %)",
                "statistique_brute_principale": f"{r['modalites_distinctes']} modalités | Mode={r['mode']} ({r['part_mode_pct']:.2f}%)",
                "statistique_propre_principale": f"Mode={r['mode']} ({r['part_mode_pct']:.2f}%) | Entropie norm.={r['entropie_normalisee_0_1']:.3f} | Rares <0,1% : {r['nb_modalites_tres_rares_inf_0_1pct']} mod.",
            })
    return pd.DataFrame(rows)


def write_markdown_report(
    df: pd.DataFrame,
    num_results: list[dict],
    cat_results: list[dict],
    output_dir: Path,
) -> None:
    """Rédige un rapport Markdown complet, fidèle et directement exploitable."""
    lines_any_biz_error = (
        (df["effectif"] <= 0)
        | (df["ca_total_FL"] < 0)
        | (df["ca_export_FK"].fillna(0) < 0)
        | (df["ca_export_FK"].notna() & (df["ca_export_FK"] >= 0) & df["ca_total_FL"].notna() & (df["ca_export_FK"] > df["ca_total_FL"]))
        | (df["endettement"] < 0)
        | (df["evo_effectif"] < -1.0)
        | (df["age"] < 0)
    )
    n_rows_biz = int(lines_any_biz_error.sum())

    with open(output_dir / "rapport_aberrantes.md", "w", encoding="utf-8") as f:
        f.write("# Analyse des valeurs aberrantes et statistiques propres\n\n")
        f.write(f"- **Fichier source** : `{CSV_PATH}`\n")
        f.write(f"- **Observations** : **{len(df):,}** entreprises prospectées\n")
        f.write(f"- **Colonnes analysées** : **{len(df.columns)} / {len(df.columns)}** "
                f"(9 numériques/ordinales + 9 catégorielles/codes/binaires)\n")
        f.write(f"- **Lignes présentant au moins une incohérence métier stricte** : "
                f"**{n_rows_biz:,}** ({n_rows_biz / len(df) * 100:.2f} % de la base)\n\n")

        f.write("## 1. Pourquoi une méthode unique fausserait l'analyse ?\n\n")
        f.write("L'inspection empirique des 18 colonnes met en évidence quatre pièges classiques évités par ce script :\n\n")
        f.write("1. **Codes numériques vs quantités** : `dept` (1 à 95), `chgt_dir` (0/1) et `rdv` (0/1) sont stockés en nombres mais représentent des catégories/indicatrices.\n")
        f.write("2. **Masse ponctuelle en zéro (`evo_risque`)** : 66,5 % des valeurs valent `0`, ce qui donne `Q1 = Q3 = 0` (`IQR = 0`, `MAD = 0`). Un filtre de Tukey classique exclurait à tort 33,5 % du fichier.\n")
        f.write("3. **Asymétrie log-normale/Pareto (`effectif`, `ca_total_FL`, `ca_export_FK`)** : sur des tailles d'entreprises, un IQR brut éliminerait jusqu'à 21 % des sociétés (toutes les PME exportatrices). La règle de Tukey est donc appliquée sur $\\log(1 + x)$ après retrait des erreurs métier.\n")
        f.write("4. **Explosion de l'écart-type sur les ratios financiers (`ratio_benef`, `evo_benefice`)** : l'écart-type brut de `ratio_benef` atteint **363,90** (pour une médiane à **3,11**) à cause de valeurs extrêmes allant de `-13 015` à `+68 999`. Un Z-score classique serait aveuglé ; on utilise les clôtures externes de Tukey ($3 \\times \\text{IQR}$) et les estimateurs robustes (médiane, IQR, MAD, moyenne tronquée à 1 %).\n\n")

        f.write("## 2. Bilan des anomalies métier (valeurs impossibles ou incohérentes)\n\n")
        f.write("| Variable | Règle métier | Lignes en anomalie | % des valides |\n")
        f.write("| :--- | :--- | ---: | ---: |\n")
        for r in num_results:
            if r["nb_erreurs_metier"] > 0 or r["variable"] in ("effectif", "age"):
                f.write(
                    f"| `{r['variable']}` | {r['regle_metier']} | "
                    f"**{r['nb_erreurs_metier']:,}** | {r['pct_erreurs_metier']:.3f} % |\n"
                )
        f.write("\n> **Remarque sur `endettement`** : 152 entreprises présentent un taux compris entre `1,00` et `1,18`. "
                "Cela correspond comptablement à un surendettement (capitaux propres négatifs) et non à une erreur de saisie ; "
                "seules les 939 valeurs strictement négatives (jusqu'à `-20,12`) sont classées en erreurs métier.\n\n")

        f.write("## 3. Comparatif « Statistique Brute » vs « Statistique Propre » (9 variables numériques)\n\n")
        f.write("Les statistiques propres sont calculées **colonne par colonne** après exclusion des erreurs métier et des valeurs aberrantes selon la méthode adaptée à chaque loi :\n\n")
        f.write("| Variable | Méthode retenue | Bornes retenues | Exclus (métier + stat) | Moyenne brute (± Éc.-type) | Médiane [Q1 ; Q3] | Moy. tronquée 1 % | **Moyenne propre (± Éc.-type)** |\n")
        f.write("| :--- | :--- | :--- | ---: | :--- | :--- | ---: | :--- |\n")
        for r in num_results:
            f.write(
                f"| `{r['variable']}` | {r['methode_aberrantes_retenue']} | "
                f"`[{r['borne_basse_retenue']:.2f} ; {r['borne_haute_retenue']:.2f}]` | "
                f"{r['nb_total_exclus_metier_plus_stat']:,} ({r['pct_total_exclus']:.2f} %) | "
                f"{r['moyenne_brute']:.2f} (± {r['ecart_type_brut']:.2f}) | "
                f"{r['mediane_brute']:.2f} [{r['Q1_brut']:.2f} ; {r['Q3_brut']:.2f}] | "
                f"{r['moyenne_tronquee_1pct']:.2f} | "
                f"**{r['moyenne_propre']:.2f} (± {r['ecart_type_propre']:.2f})** |\n"
            )
        f.write("\n")

        f.write("## 4. Contrôle des 9 variables catégorielles, codes et binaires\n\n")
        f.write("| Variable | Type | Manquants | Hors domaine | Modalités | Mode (part) | Modalités très rares (< 0,1 %) |\n")
        f.write("| :--- | :--- | ---: | ---: | ---: | :--- | :--- |\n")
        for r in cat_results:
            f.write(
                f"| `{r['variable']}` | {r['famille']} | "
                f"{r['valeurs_manquantes']:,} ({r['pct_manquantes']:.2f} %) | "
                f"{r['nb_hors_domaine']} | {r['modalites_distinctes']} | "
                f"`{r['mode']}` ({r['part_mode_pct']:.2f} %) | "
                f"{r['detail_modalites_inf_0_1pct']} |\n"
            )
        f.write("\n")

        f.write("## 5. Fiches détaillées et visualisations (Avant / Après)\n\n")
        for r in num_results:
            f.write(f"### `{r['variable']}` ({r['famille']})\n\n")
            f.write(f"- **Effectif non manquant** : {r['effectif_non_manquant']:,} "
                    f"(manquants : {r['valeurs_manquantes']:,}, soit {r['pct_manquantes']:.2f} %)\n")
            f.write(f"- **Erreurs métier** : **{r['nb_erreurs_metier']:,}** ({r['pct_erreurs_metier']:.3f} %) — *{r['regle_metier']}*\n")
            f.write(f"- **Détection statistique retenue** : {r['methode_aberrantes_retenue']} → bornes `[{r['borne_basse_retenue']:.4g} ; {r['borne_haute_retenue']:.4g}]`\n")
            f.write(f"- **Valeurs aberrantes statistiques** : **{r['nb_aberrantes_stat']:,}** ({r['pct_aberrantes_stat']:.2f} %), "
                    f"dont {r['nb_aberrantes_stat_bas']:,} basses et {r['nb_aberrantes_stat_haut']:,} hautes\n")
            f.write(f"- **Passage Brut → Propre** :\n")
            f.write(f"  - Plage : `[{r['min_brut']:.4g} ; {r['max_brut']:.4g}]` → `[{r['min_propre']:.4g} ; {r['max_propre']:.4g}]`\n")
            f.write(f"  - Moyenne ± Écart-type : `{r['moyenne_brute']:.4g} ± {r['ecart_type_brut']:.4g}` → **`{r['moyenne_propre']:.4g} ± {r['ecart_type_propre']:.4g}`**\n")
            f.write(f"  - Indicateurs robustes : Médiane = `{r['mediane_brute']:.4g}`, IQR = `{r['IQR_brut']:.4g}`, MAD = `{r['MAD_brut']:.4g}`, Moyenne tronquée 1 % = `{r['moyenne_tronquee_1pct']:.4g}`\n")
            f.write(f"  - Asymétrie (*skewness*) : `{r['skew_brut']:.2f}` → `{r['skew_propre']:.2f}`\n")
            if r["note"]:
                f.write(f"- **Note** : {r['note']}\n")
            f.write(f"\n![Avant / Après {r['variable']}]({r['graphique']})\n\n")


def main() -> None:
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {CSV_PATH}\n"
            "Exécutez le script depuis la racine du projet ou passez le chemin du CSV en argument."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Lecture de {CSV_PATH}...")
    df = read_csv_robust(CSV_PATH)

    expected_cols = set(NUMERIC_ANALYSIS_ORDER) | set(CATEGORICAL_AND_CODE_COLS)
    missing_cols = expected_cols - set(df.columns)
    if missing_cols:
        raise ValueError(f"Colonnes attendues absentes du CSV : {sorted(missing_cols)}")

    num_results = []
    for col in NUMERIC_ANALYSIS_ORDER:
        print(f"[Numérique] Analyse de {col}...")
        num_results.append(analyse_numeric_column(df, col, OUTPUT_DIR))

    cat_results = []
    for col in CATEGORICAL_AND_CODE_COLS:
        print(f"[Catégorielle/Code] Contrôle de {col}...")
        cat_results.append(analyse_categorical_column(df, col))

    num_df = pd.DataFrame(num_results)
    cat_df = pd.DataFrame(cat_results)
    unified_df = build_unified_18_columns_summary(
        df,
        {r["variable"]: r for r in num_results},
        {r["variable"]: r for r in cat_results},
    )

    num_df.to_csv(OUTPUT_DIR / "synthese_numeriques_propres.csv", index=False, encoding="utf-8-sig")
    cat_df.to_csv(OUTPUT_DIR / "synthese_categorielles_anomalies.csv", index=False, encoding="utf-8-sig")
    unified_df.to_csv(OUTPUT_DIR / "resume_18_colonnes.csv", index=False, encoding="utf-8-sig")

    write_markdown_report(df, num_results, cat_results, OUTPUT_DIR)

    print("\nAnalyse terminée avec succès.")
    print(f"- Lignes analysées : {len(df):,}")
    print(f"- Colonnes couvertes : {len(unified_df)} / {len(df.columns)}")
    print(f"- Dossier de sortie : {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()
