"""
Rassemble dans un seul classeur Excel le jeu de données propre et la trace de son traitement :
  - feuille « donnees »     : DATA/cleaned/base_prospect_nettoyee.csv (sortie de nettoyage_des_donnees.py) ;
  - feuille « traitements » : une ligne par variable (manquants d'origine, traitement, valeurs modifiées, source) ;
  - feuille « a_savoir »    : points non traités et recommandations des profils non appliquées.

Aucune valeur n'est inventée : les chiffres sont recalculés ici en comparant la base brute
(DATA/base_prospect.csv) et la base nettoyée ; les textes citent le script ou les fichiers de outputs/.

Exécution depuis Application_BI/ : py -3.13 scripts/univarie/exporter_base_propre.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

RACINE = Path(__file__).resolve().parents[2]
BRUT = RACINE / "DATA" / "base_prospect.csv"
PROPRE = RACINE / "DATA" / "cleaned" / "base_prospect_nettoyee.csv"
SORTIE = RACINE / "DATA" / "cleaned" / "base_prospect_propre.xlsx"

SCRIPT = "scripts/univarie/nettoyage_des_donnees.py"
NET = "outputs/univarie/résultats_du_nettoyage"
PROFIL = "outputs/univarie/résultats_analyses/{}/profil.ipynb"


def nb_differences(a: pd.Series, b: pd.Series) -> int:
    """Nombre de cellules différentes (un NA remplacé compte comme une modification)."""
    meme = (a == b) | (a.isna() & b.isna())
    if pd.api.types.is_float_dtype(a) and pd.api.types.is_float_dtype(b):
        meme |= (a - b).abs() < 1e-12
    return int((~meme).sum())


def main() -> None:
    brut = pd.read_csv(BRUT, encoding="cp1252")
    propre = pd.read_csv(PROPRE, encoding="utf-8-sig")
    doublon = brut.duplicated()
    unique = brut.loc[~doublon].reset_index(drop=True)
    assert len(unique) == len(propre), "la base nettoyée ne correspond pas à la base brute sans doublons"

    # Comparaison sur le même type que dans le fichier propre (chgt_dir y est stocké en texte)
    unique_cmp = unique.copy()
    unique_cmp["chgt_dir"] = unique_cmp["chgt_dir"].map(lambda x: x if pd.isna(x) else str(x))

    traitements = {
        "endettement": (f"Valeurs hors [-1, 1] remplacées par tirage aléatoire dans la loi des valeurs de [-1, 1] "
                        f"(générateur du binôme, graine 42). Valeurs brutes hors [-1, 1] : "
                        f"{int((unique.endettement < -1).sum())} sous -1 et {int((unique.endettement > 1).sum())} au-dessus de 1.",
                        f"{SCRIPT} ; {NET}/endettement/resume_nettoyage.md"),
        "risque": ("Manquants remplacés par tirage aléatoire simple selon les fréquences observées "
                   "(traitement du binôme, graine 42).", f"{SCRIPT} ; {NET}/risque/resume_nettoyage.md"),
        "evo_risque": ("Manquants remplacés par tirage aléatoire simple selon les fréquences observées "
                       "(traitement du binôme, graine 42).", f"{SCRIPT} ; {NET}/evo_risque/resume_nettoyage.md"),
        "type_com": ("Manquants remplacés par tirage aléatoire simple selon les fréquences observées "
                     "(traitement du binôme, graine 42).", f"{SCRIPT} ; {NET}/type_com/resume_nettoyage.md"),
        "chgt_dir": ("Manquants codés dans une 3e modalité « Non renseigné » (traitement du binôme).",
                     f"{SCRIPT} ; {NET}/chgt_dir/resume_nettoyage.md ; {PROFIL.format('chgt_dir')}"),
        "ca_export_FK": ("Manquants remplacés par tirage parmi les exports observés compris entre 0 et le CA total, "
                         "sans dépasser le CA total de la ligne (générateur séparé, graine 43 ; ajout du 08/12/2026 "
                         "demandé par l'étudiant).", f"{SCRIPT} ; {NET}/ca_export_FK/resume_nettoyage.md"),
    }

    lignes = []
    for col in brut.columns:
        na_brut = int(brut[col].isna().sum())
        na_unique = int(unique[col].isna().sum())
        modif = nb_differences(unique_cmp[col], propre[col])
        action, source = traitements.get(col, ("Aucun traitement : valeurs reprises telles quelles.",
                                               f"{SCRIPT} ; {NET}/rapport_nettoyage.md ; {PROFIL.format(col)}"))
        lignes.append({
            "variable": col,
            "NA dans la base brute (108 576 lignes)": na_brut,
            "NA après retrait des doublons": na_unique,
            "traitement": action,
            "valeurs modifiées dans le fichier propre": modif,
            "NA restants": int(propre[col].isna().sum()),
            "source": source,
        })
    lignes.append({
        "variable": "ca_export_FK_manquant (ajoutée)",
        "NA dans la base brute (108 576 lignes)": "",
        "NA après retrait des doublons": "",
        "traitement": "Indicatrice : 1 si ca_export_FK manquait dans la base brute, 0 sinon (ajout du 08/12/2026).",
        "valeurs modifiées dans le fichier propre": int(propre["ca_export_FK_manquant"].sum()),
        "NA restants": int(propre["ca_export_FK_manquant"].isna().sum()),
        "source": SCRIPT,
    })
    lignes.append({
        "variable": "(lignes) doublons exacts",
        "NA dans la base brute (108 576 lignes)": "",
        "NA après retrait des doublons": "",
        "traitement": (f"{int(doublon.sum())} lignes identiques à une autre sur les 18 colonnes d'origine, repérées dans la "
                       f"base brute et retirées en fin de traitement : {len(brut):,} → {len(propre):,} lignes."
                       ).replace(",", " "),
        "valeurs modifiées dans le fichier propre": int(doublon.sum()),
        "NA restants": "",
        "source": f"{SCRIPT} ; {NET}/rapport_nettoyage.md",
    })
    feuille_traitements = pd.DataFrame(lignes)

    # Points à savoir : chacun recalculé ici
    obs = propre["ca_export_FK_manquant"] == 0
    exp_neg = int((propre.loc[obs, "ca_export_FK"] < 0).sum())
    exp_sup = int((propre.loc[obs, "ca_export_FK"] > propre.loc[obs, "ca_total_FL"]).sum())
    exp_err = int(((propre.ca_export_FK < 0) | (propre.ca_export_FK > propre.ca_total_FL)).sum())
    couples_bruts = set(map(tuple, unique[["risque", "evo_risque"]].dropna().astype(str).values))
    couples = propre[["risque", "evo_risque"]].astype(str).apply(tuple, axis=1)
    nouveaux = couples[~couples.isin(couples_bruts)]
    taux = propre.groupby("ca_export_FK_manquant")["rdv"].mean() * 100
    ap = propre["forme_jur_simpl"] == "Affaire personnelle"
    ap_manque, ap_tout = ap[~obs].mean() * 100, ap.mean() * 100
    parts = propre["forme_jur_simpl"].value_counts(normalize=True) * 100
    rares = parts[parts < 0.1]

    a_savoir = [
        ("endettement", "Recommandation du profil non suivie",
         f"Le profil demande de corriger les {int((brut.endettement < 0).sum())} valeurs négatives (erreurs comptables) "
         f"et dit que les valeurs > 1 sont réelles. Le script du binôme fait autre chose : il remplace les valeurs hors "
         f"[-1, 1] ({int((unique.endettement > 1).sum())} valeurs > 1 et {int((unique.endettement < -1).sum())} < -1). "
         f"Il reste {int((propre.endettement < 0).sum())} valeurs négatives dans le fichier propre.",
         f"{PROFIL.format('endettement')} ; {SCRIPT}"),
        ("ca_export_FK", "Erreurs métier non traitées",
         f"{exp_err} lignes ont un export négatif ou supérieur au CA total ({exp_neg} export < 0, {exp_sup} export > CA "
         f"total ; une ligne peut cumuler les deux). Ce sont toutes des valeurs observées : aucune valeur imputée n'est dans ce cas.",
         f"{PROFIL.format('ca_export_FK')} (727 erreurs métier) ; calcul sur le fichier propre"),
        ("ca_total_FL", "Erreurs métier non traitées",
         f"{int((propre.ca_total_FL < 0).sum())} lignes ont un CA total négatif.",
         f"{PROFIL.format('ca_total_FL')} ; calcul sur le fichier propre"),
        ("evo_effectif", "Erreurs métier non traitées",
         f"{int((propre.evo_effectif < -1).sum())} lignes ont evo_effectif < -1 (baisse de plus de 100 %, impossible selon le profil).",
         f"{PROFIL.format('evo_effectif')} ; calcul sur le fichier propre"),
        ("risque", "Recommandation du profil non suivie",
         "Le profil recommande de garder les 936 manquants dans une modalité « Non renseigné » ; le script du binôme "
         "les remplace par tirage aléatoire.", f"{PROFIL.format('risque')} ; {SCRIPT}"),
        ("type_com", "Recommandation du profil non suivie",
         "Le profil recommande de garder les 1 079 manquants dans une modalité « Non renseigné » ; le script du binôme "
         "les remplace par tirage aléatoire.", f"{PROFIL.format('type_com')} ; {SCRIPT}"),
        ("evo_risque", "Recommandation du profil non suivie",
         "Le profil recommande une indicatrice de manque et une imputation par 0 pour les 1 538 manquants ; le script "
         "du binôme les remplace par tirage aléatoire, sans indicatrice.", f"{PROFIL.format('evo_risque')} ; {SCRIPT}"),
        ("risque × evo_risque", "Limite du tirage aléatoire simple",
         f"Les deux variables sont tirées séparément : {len(nouveaux)} lignes portent un couple absent de la base brute "
         f"({', '.join(sorted({f'{a} / {b}' for a, b in nouveaux}))}).",
         "calcul : couples du fichier propre comparés aux couples de la base brute"),
        ("ca_export_FK_manquant", "Information utile pour l'analyse",
         f"Taux de rendez-vous : {taux.get(1, float('nan')):.1f} % quand l'export manquait, "
         f"{taux.get(0, float('nan')):.1f} % sinon. Les manques sont à {ap_manque:.0f} % des affaires personnelles "
         f"(contre {ap_tout:.1f} % dans tout le fichier). L'indicatrice garde cette trace après imputation.",
         "calcul sur le fichier propre"),
        ("variables à queue lourde", "Recommandation du profil non appliquée",
         "Les profils de effectif, ca_total_FL, ca_export_FK, evo_benefice, ratio_benef et evo_effectif conseillent de "
         "garder les valeurs extrêmes et de travailler en échelle ln(1+x) : les valeurs sont gardées brutes dans le fichier.",
         "outputs/univarie/résultats_analyses/<variable>/profil.ipynb"),
        ("age", "Option du profil non appliquée",
         f"Plafonnement (winsorisation) jugé utile seulement pour des modèles paramétriques ; "
         f"{int((propre.age > 55.5).sum())} entreprises ont plus de 55,5 ans (maximum {int(propre.age.max())} ans).",
         PROFIL.format("age")),
        ("forme_jur_simpl", "Option du profil non appliquée",
         "Regroupement des modalités rares (< 0,1 %) dans « Autres » si un modèle l'exige : "
         + ", ".join(f"{m} ({p:.2f} %)" for m, p in rares.items()) + ".",
         PROFIL.format("forme_jur_simpl")),
        ("comptes des fichiers resume_nettoyage.md", "Lecture des chiffres",
         "Les fichiers de résultats_du_nettoyage comptent sur la base brute avec doublons (108 576 lignes). Exemple : "
         f"chgt_dir {int(brut.chgt_dir.isna().sum()):,} manquants dans la base brute ; ".replace(",", " ")
         + f"{int((propre.chgt_dir == 'Non renseigné').sum()):,} « Non renseigné » dans le fichier propre ".replace(",", " ")
         + f"({int(brut.loc[doublon, 'chgt_dir'].isna().sum())} manquants étaient dans des doublons).",
         f"{NET}/chgt_dir/resume_nettoyage.md ; calcul sur le fichier propre"),
    ]
    feuille_a_savoir = pd.DataFrame(a_savoir, columns=["variable", "nature", "constat vérifié", "source"])

    with pd.ExcelWriter(SORTIE, engine="openpyxl") as xl:
        propre.to_excel(xl, sheet_name="donnees", index=False)
        feuille_traitements.to_excel(xl, sheet_name="traitements", index=False)
        feuille_a_savoir.to_excel(xl, sheet_name="a_savoir", index=False)
        entete = PatternFill("solid", fgColor="DDEBF7")
        for nom, largeurs in (("donnees", None), ("traitements", [26, 18, 16, 70, 18, 12, 60]),
                              ("a_savoir", [26, 30, 80, 55])):
            ws = xl.sheets[nom]
            ws.freeze_panes = "A2"
            for cellule in ws[1]:
                cellule.font = Font(bold=True)
                cellule.fill = entete
                cellule.alignment = Alignment(wrap_text=True, vertical="top")
            if largeurs is None:
                for i, col in enumerate(propre.columns, start=1):
                    ws.column_dimensions[get_column_letter(i)].width = max(12, len(col) + 2)
                ws.auto_filter.ref = ws.dimensions
                continue
            for i, largeur in enumerate(largeurs, start=1):
                ws.column_dimensions[get_column_letter(i)].width = largeur
            for ligne in ws.iter_rows(min_row=2):
                for cellule in ligne:
                    cellule.alignment = Alignment(wrap_text=True, vertical="top")

    print(f"Classeur écrit : {SORTIE} ({len(propre):,} lignes, {propre.shape[1]} colonnes)")


if __name__ == "__main__":
    main()
