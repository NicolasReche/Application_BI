"""
Script de nettoyage de DATA/base_prospect.csv basé sur les recommandations
de outputs/résultats_analyses/[var_name]/profil.ipynb et les lois de distribution
de outputs/synthese_distributions.csv.

Principes :
  - Ne nettoie une variable que si son profil.ipynb le recommande.
  - Privilégie le remplacement ciblé (tirage aléatoire suivant la loi de la variable
    ou modalité dédiée 'Non renseigné') plutôt que la suppression de lignes/colonnes,
    afin de ne pas perdre d'information.
  - Crée outputs/résultats_du_nettoyage/ avec un sous-dossier uniquement pour
    les variables effectivement nettoyées.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CSV_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("../DATA/base_prospect.csv")
CLEAN_DIR= Path("../DATA/cleaned")
PROFILS_DIR = Path("../outputs/univarie/résultats_analyses")
DISTRIB_CSV = Path("../outputs/univarie/synthese_distributions.csv")
OUTPUT_DIR = Path("../outputs/univarie/résultats_du_nettoyage")

RNG = np.random.default_rng(42)


def read_csv_robust(path: Path) -> pd.DataFrame:
    """Lit le CSV en testant les encodages français courants."""
    last_error = None
    for enc in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            return pd.read_csv(path, encoding=enc, sep=",")
        except UnicodeDecodeError as e:
            last_error = e
    raise RuntimeError(f"Impossible de lire {path} : {last_error}")


CUSTOM_CATEGORY_ORDERS: dict[str, list[str]] = {
    "risque": ["14", "11-13", "8-10", "7", "1-6"],
}


def ordered_value_counts(series: pd.Series, var_name: str) -> pd.Series:
    """Retourne les effectifs dans l'ordre logique (et non par grandeur)."""
    counts = series.fillna("NA").astype(str).value_counts()
    if var_name in CUSTOM_CATEGORY_ORDERS:
        order = [c for c in CUSTOM_CATEGORY_ORDERS[var_name] if c in counts.index]
        others = [c for c in counts.index if c not in order]
        return counts.reindex(order + sorted(others))
    try:
        non_special = [c for c in counts.index if c not in ("Non renseigné", "NA")]
        sorted_vals = sorted(non_special, key=lambda x: float(x))
        special = [c for c in ("Non renseigné", "NA") if c in counts.index]
        return counts.reindex(sorted_vals + special)
    except ValueError:
        return counts.reindex(sorted(counts.index))


def get_cleaning_advice(var_name: str) -> str:
    """Extrait la section 'Intérêt réel d'un nettoyage' depuis profil.ipynb."""
    nb_path = PROFILS_DIR / var_name / "profil.ipynb"
    if not nb_path.exists():
        return ""
    with open(nb_path, encoding="utf-8") as f:
        nb = json.load(f)
    for cell in nb.get("cells", []):
        src = "".join(cell.get("source", []))
        if "Intérêt réel d'un nettoyage" in src:
            return src.split("\n\n", 1)[-1].strip()
    return ""


def get_distribution_info(var_name: str, distrib_df: pd.DataFrame | None) -> str:
    """Récupère la conclusion sur la loi de la variable depuis synthese_distributions.csv."""
    if distrib_df is None or distrib_df.empty:
        return ""
    row = distrib_df[distrib_df["variable"] == var_name]
    if row.empty:
        return ""
    return str(row.iloc[0].get("conclusion", ""))


def sample_from_distribution(valid_series: pd.Series, n: int, distrib_info: str) -> np.ndarray:
    """
    Tire n valeurs aléatoires suivant la loi de la variable :
    - Si log-normale mentionnée et valeurs > 0 disponibles : tirage log-normal ajusté.
    - Sinon : tirage empirique (bootstrap) sur les valeurs valides.
    """
    vals = valid_series.dropna().to_numpy(dtype=float)
    pos_vals = vals[vals > 0]

    if "log-normale" in distrib_info.lower() and len(pos_vals) >= 30:
        log_vals = np.log(pos_vals)
        mu, sigma = float(np.mean(log_vals)), float(np.std(log_vals))
        draws = RNG.lognormal(mean=mu, sigma=sigma, size=n)
        # Borner aux bornes observées pour éviter des valeurs irréalistes
        return np.clip(draws, float(pos_vals.min()), float(pos_vals.max()))

    return RNG.choice(vals, size=n, replace=True)


def save_variable_artifacts(
    var_name: str,
    before: pd.Series,
    after: pd.Series,
    action: str,
    justification: str,
    n_modified: int,
) -> None:
    """Crée outputs/résultats_du_nettoyage/<var_name>/ avec rapport et graphique."""
    var_dir = OUTPUT_DIR / var_name
    var_dir.mkdir(parents=True, exist_ok=True)

    # Rapport markdown
    md_lines = [
        f"# Nettoyage de `{var_name}`",
        "",
        f"- **Action appliquée** : {action}",
        f"- **Valeurs modifiées** : {n_modified:,} / {len(before):,}",
        f"- **Justification** : {justification}",
        "",
    ]
    if pd.api.types.is_numeric_dtype(after):
        md_lines += [
            "## Statistiques avant / après",
            f"- **Avant** : min={before.min():.4g}, médiane={before.median():.4g}, max={before.max():.4g}, NA={before.isna().sum()}",
            f"- **Après** : min={after.min():.4g}, médiane={after.median():.4g}, max={after.max():.4g}, NA={after.isna().sum()}",
        ]
    else:
        md_lines += [
            "## Modalités avant / après",
            f"- **Avant** : {before.nunique(dropna=True)} modalités, NA={before.isna().sum()}",
            f"- **Après** : {after.nunique(dropna=True)} modalités, NA={after.isna().sum()}",
        ]

    with open(var_dir / "resume_nettoyage.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    # Graphique avant / après
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    is_binary = after.dropna().nunique() <= 2
    if pd.api.types.is_numeric_dtype(after) and not is_binary:
        axes[0].hist(before.dropna(), bins=40, color="#d9534f", alpha=0.8)
        axes[0].set_title(f"{var_name} — Avant")
        axes[0].set_xlabel(var_name)
        axes[0].set_ylabel("Effectif")
        axes[1].hist(after.dropna(), bins=40, color="#2ca02c", alpha=0.8)
        axes[1].set_title(f"{var_name} — Après")
        axes[1].set_xlabel(var_name)
        axes[1].set_ylabel("Effectif")
    else:
        ordered_value_counts(before, var_name).head(12).plot(kind="bar", ax=axes[0], color="#d9534f")
        axes[0].set_title(f"{var_name} — Avant")
        axes[0].set_xlabel(var_name)
        axes[0].set_ylabel("Effectif")
        ordered_value_counts(after, var_name).head(12).plot(kind="bar", ax=axes[1], color="#2ca02c")
        axes[1].set_title(f"{var_name} — Après")
        axes[1].set_xlabel(var_name)
        axes[1].set_ylabel("Effectif")
    fig.tight_layout()
    fig.savefig(var_dir / "avant_apres.png", dpi=140)
    plt.close(fig)


def main() -> None:
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Fichier introuvable : {CSV_PATH}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = read_csv_robust(CSV_PATH)
    distrib_df = read_csv_robust(DISTRIB_CSV) if DISTRIB_CSV.exists() else None

    cleaned_logs: list[str] = []
    skipped_logs: list[str] = []

    # Ajouts du 08/12/2026 (demande de l'étudiant), sans toucher aux tirages du binôme :
    # - doublons exacts repérés sur les données brutes, mais retirés seulement à la fin,
    #   pour que les tirages de risque, evo_risque, type_com et endettement restent identiques ;
    # - trace des ca_export_FK manquants, relevée avant imputation.
    doublon = df.duplicated()
    export_manquant = df["ca_export_FK"].isna().astype(int)

    for col in df.columns:
        advice = get_cleaning_advice(col)
        distrib_info = get_distribution_info(col, distrib_df)

        # 1. Cas où le profil recommande explicitement un nettoyage ciblé (ex: endettement hors [-1, 1])
        if col == "endettement":
            before = df[col].copy()
            mask_err = (df[col] < -1) | (df[col] > 1)
            n_err = int(mask_err.sum())
            if n_err > 0:
                valid = df.loc[(df[col] >= -1) & (df[col] <= 1), col]
                df.loc[mask_err, col] = sample_from_distribution(valid, n_err, distrib_info)
                save_variable_artifacts(
                    col,
                    before,
                    df[col],
                    action="Remplacement des valeurs hors [-1, 1] par tirage aléatoire suivant la loi valide",
                    justification=(
                        "Le ratio capitaux propres / total bilan peut être négatif (pertes accumulées), "
                        "mais doit rester compris entre -1 et 1. Les valeurs hors [-1, 1] sont remplacées "
                        "par tirage sur la distribution valide [-1, 1] afin de préserver les autres colonnes."
                    ),
                    n_modified=n_err,
                )
                cleaned_logs.append(f"- `{col}` : {n_err} valeurs hors [-1, 1] remplacées par tirage aléatoire.")
                continue

        # 1 bis. ca_export_FK (08/12/2026) : manquants tirés parmi les valeurs observées valides,
        #        calculé sur les lignes conservées et avec un générateur séparé (graine 43)
        if col == "ca_export_FK" and df[col].isna().any():
            before = df[col].copy()
            unique = df.loc[~doublon]
            na = unique[col].isna()
            n_na = int(na.sum())
            valid = unique.loc[(unique[col] >= 0) & (unique[col] <= unique["ca_total_FL"]), col].to_numpy()
            rng = np.random.default_rng(43)  # générateur séparé : les tirages des autres colonnes ne changent pas
            plafond = unique.loc[na, "ca_total_FL"].clip(lower=0).to_numpy()
            tirage = rng.choice(valid, size=n_na)
            while (trop := tirage > plafond).any():  # pas d'export supérieur au chiffre d'affaires
                tirage[trop] = rng.choice(valid, size=int(trop.sum()))
            df.loc[na[na].index, col] = tirage
            part_ap = (unique.loc[na, "forme_jur_simpl"] == "Affaire personnelle").mean() * 100
            # (les doublons gardent leur NA : ils sont retirés à la fin)
            save_variable_artifacts(
                col,
                before.loc[~doublon],
                df.loc[~doublon, col],
                action="Imputation des NA par tirage aléatoire selon la loi empirique des valeurs valides",
                justification=(
                    f"Remplacement des {n_na:,} valeurs manquantes ({n_na / int((~doublon).sum()) * 100:.2f} %) par tirage parmi "
                    "les valeurs observées comprises entre 0 et le CA total, sans dépasser le CA total de la ligne. "
                    f"Limite : le manque n'est pas réparti au hasard ({part_ap:.0f} % des manques sont des affaires "
                    "personnelles) ; la colonne ca_export_FK_manquant en garde la trace."
                ),
                n_modified=n_na,
            )
            cleaned_logs.append(f"- `{col}` : {n_na} NA imputés par tirage aléatoire empirique.")
            continue

        # 2. Cas où le profil mentionne des NA :
        #    - chgt_dir (manque fortement structuré MAR, 35 766 NA) -> 3ème modalité 'Non renseigné'
        #    - autres variables (risque, type_com, evo_risque) -> tirage aléatoire empirique
        if "'Non renseigné'" in advice or "'Manquant'" in advice or col == "evo_risque":
            n_na = int(df[col].isna().sum())
            if n_na > 0:
                before = df[col].copy()
                if col == "chgt_dir":
                    df[col] = df[col].astype("object").fillna("Non renseigné")
                    action = "Encodage des NA en 3ème modalité 'Non renseigné'"
                    justification = (
                        f"Manque fortement structuré (MAR, {n_na:,} NA soit {n_na / len(df) * 100:.1f} %) : "
                        "isoler les valeurs manquantes dans une 3ème catégorie 'Non renseigné' préserve "
                        "l'information sans supprimer de lignes ni biaiser les modalités '0' et '1'."
                    )
                    cleaned_logs.append(f"- `{col}` : {n_na} NA isolés en `'Non renseigné'`.")
                else:
                    valid_vals = df[col].dropna().to_numpy()
                    df.loc[df[col].isna(), col] = RNG.choice(valid_vals, size=n_na, replace=True)
                    action = "Imputation des NA par tirage aléatoire selon la loi empirique"
                    justification = (
                        f"Remplacement des {n_na:,} valeurs manquantes ({n_na / len(df) * 100:.2f} %) "
                        "par tirage aléatoire pondéré selon les fréquences observées (approche univariée, "
                        "sans créer de modalité supplémentaire ni perdre de lignes)."
                    )
                    cleaned_logs.append(f"- `{col}` : {n_na} NA imputés par tirage aléatoire empirique.")

                save_variable_artifacts(
                    col,
                    before,
                    df[col],
                    action=action,
                    justification=justification,
                    n_modified=n_na,
                )
                continue

        # 3. Aucun nettoyage requis / ne pas supprimer
        skipped_logs.append(f"- `{col}` : conservée telle quelle ({advice[:100]}...)")

    df["ca_export_FK_manquant"] = export_manquant
    cleaned_logs.append(f"- `ca_export_FK_manquant` : colonne ajoutée ({int(export_manquant[~doublon].sum())} lignes à 1).")

    # Doublons exacts (sur les 18 colonnes d'origine) : retirés en dernier
    n_doublons = int(doublon.sum())
    df = df.loc[~doublon].reset_index(drop=True)
    cleaned_logs.append(f"- Doublons exacts : {n_doublons} lignes supprimées (repérées sur les données brutes).")

    # Sauvegarde de la base nettoyée
    cleaned_csv = CLEAN_DIR / "base_prospect_nettoyee.csv"
    df.to_csv(cleaned_csv, index=False, encoding="utf-8-sig")

    # Rapport global
    report_lines = [
        "# Rapport global de nettoyage",
        "",
        f"- **Source** : `{CSV_PATH}` ({len(df):,} lignes, {len(df.columns)} colonnes)",
        f"- **Sortie nettoyée** : `{cleaned_csv}`",
        f"- **Variables nettoyées** : {len(cleaned_logs)}",
        "",
        "## Variables nettoyées",
        *(cleaned_logs or ["- Aucune"]),
        "",
        "## Variables conservées sans modification",
        *skipped_logs,
    ]
    with open(OUTPUT_DIR / "rapport_nettoyage.md", "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines) + "\n")

    print(f"Nettoyage terminé : {len(cleaned_logs)} variable(s) nettoyée(s).")
    print(f"- Base nettoyée : {cleaned_csv.resolve()}")
    print(f"- Rapport       : {(OUTPUT_DIR / 'rapport_nettoyage.md').resolve()}")


if __name__ == "__main__":
    main()
