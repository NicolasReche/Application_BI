# Fonctions communes à l'analyse bivariée catégorielle × catégorielle : elles calculent et dessinent,
# l'interprétation reste dans chaque notebook. Méthode détaillée :
# notebooks/analyse_bivariee/cat_x_cat/METHODE.md
# Aide : code produit avec Claude Code (IA), 07/12/2026
import itertools
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

# outils_univarie.py est rangé dans scripts/univarie/ (réorganisation du 07/12/2026)
sys.path.insert(0, str(Path(__file__).resolve().parent / "univarie"))
import outils_univarie as ou

MANQUANT = "(manquant)"
FICHIER_NETTOYE = ou.RACINE / "DATA" / "cleaned" / "base_prospect_nettoyee.csv"


def charger_donnees_nettoyees():
    """Charge les données APRÈS nettoyage (DATA/cleaned/base_prospect_nettoyee.csv, produit par
    scripts/univarie/nettoyage_des_donnees.py) : manquants de risque, evo_risque et type_com imputés,
    endettement corrigé. Seul `chgt_dir` est ré-ajusté : sa modalité « Non renseigné » redevient un manquant,
    pour que la variable reste binaire (0/1) ; `manquants="modalite"` permet de l'afficher quand même."""
    df = pd.read_csv(FICHIER_NETTOYE, encoding="utf-8")
    df["chgt_dir"] = pd.to_numeric(df["chgt_dir"], errors="coerce")  # '0.0' / '1.0' → nombres ; « Non renseigné » → NaN
    return df

# Variables catégorielles du projet (consigne : nominales, ordinales, binaires)
NOMINALES = ["code_cr", "dept", "type_com", "activite", "actionnaire", "forme_jur_simpl"]
ORDINALES = ["risque", "evo_risque"]
BINAIRES = ["chgt_dir", "rdv"]
CATEGORIELLES = NOMINALES + ORDINALES + BINAIRES

# Ordre des modalités des variables ordinales (libellés tels que renvoyés par `_libelle`)
ORDRES = {
    "risque": ["1-6", "7", "8-10", "11-13", "14"],
    "evo_risque": [str(i) for i in range(-4, 5)],
}


# ---------- Préparation ----------

def _libelle(v):
    """Libellé texte d'une modalité ; 1.0 devient « 1 » (variables lues en décimal à cause des manquants)."""
    if isinstance(v, (float, np.floating)) and float(v).is_integer():
        return str(int(v))
    return str(v)


def _preparer(x, y, manquants="exclure"):
    """Deux variables alignées, en texte.
    manquants = "exclure"  : on retire les lignes où x ou y manque (cas pour les tests) ;
    manquants = "modalite" : l'absence devient la modalité « (manquant) » (pour la décrire)."""
    if manquants not in ("exclure", "modalite"):
        raise ValueError('manquants doit valoir "exclure" ou "modalite"')
    d = pd.DataFrame({"x": x, "y": y})
    if manquants == "exclure":
        d = d.dropna()
    for c in d:
        d[c] = d[c].map(lambda v: MANQUANT if pd.isna(v) else _libelle(v))
    return d


def _ordonner(table, ordre_x, ordre_y):
    """Lignes et colonnes triées selon l'ordre donné (variable ordinale), sinon par effectif décroissant."""
    lignes = list(ordre_x) if ordre_x is not None else list(table.sum(axis=1).sort_values(ascending=False).index)
    colonnes = list(ordre_y) if ordre_y is not None else list(table.sum(axis=0).sort_values(ascending=False).index)
    for ordre, present, nom in ((lignes, table.index, "x"), (colonnes, table.columns, "y")):
        absentes = set(present) - set(ordre) - {MANQUANT}
        if absentes:
            raise ValueError(f"Modalités de {nom} absentes de l'ordre donné : {absentes}")
    lignes = [m for m in lignes if m in table.index] + ([MANQUANT] if MANQUANT in table.index and MANQUANT not in lignes else [])
    colonnes = [m for m in colonnes if m in table.columns] + ([MANQUANT] if MANQUANT in table.columns and MANQUANT not in colonnes else [])
    return table.loc[lignes, colonnes]


def croiser(x, y, manquants="exclure", ordre_x=None, ordre_y=None):
    """Table de contingence SANS marges (effectifs), lignes = modalités de x, colonnes = modalités de y."""
    d = _preparer(x, y, manquants)
    if len(d) == 0:
        raise ValueError("Aucune ligne commune sans valeur manquante")
    return _ordonner(pd.crosstab(d["x"], d["y"]), ordre_x, ordre_y)


# ---------- Tableaux ----------

def table_contingence(x, y, manquants="exclure", ordre_x=None, ordre_y=None):
    """Table de contingence avec totaux (lignes et colonnes)."""
    t = croiser(x, y, manquants, ordre_x, ordre_y)
    t = t.copy()
    t.loc["Total"] = t.sum(axis=0)
    t["Total"] = t.sum(axis=1)
    return t


def profils(x, y, sens="lignes", manquants="exclure", ordre_x=None, ordre_y=None):
    """Pourcentages. sens = "lignes" : répartition de y DANS chaque modalité de x (chaque ligne = 100 %) ;
    sens = "colonnes" : répartition de x dans chaque modalité de y ; sens = "total" : part de chaque case."""
    t = croiser(x, y, manquants, ordre_x, ordre_y)
    if sens == "lignes":
        p = t.div(t.sum(axis=1), axis=0)
    elif sens == "colonnes":
        p = t.div(t.sum(axis=0), axis=1)
    elif sens == "total":
        p = t / t.values.sum()
    else:
        raise ValueError('sens doit valoir "lignes", "colonnes" ou "total"')
    return (100 * p).round(2)


def effectifs_theoriques(t):
    """Effectifs attendus si x et y étaient indépendantes : (total ligne × total colonne) / n."""
    return pd.DataFrame(np.outer(t.sum(axis=1), t.sum(axis=0)) / t.values.sum(), index=t.index, columns=t.columns)


def residus_standardises(x, y, manquants="exclure", ordre_x=None, ordre_y=None):
    """Résidus standardisés ajustés : (observé − attendu) / écart-type. Ils disent OÙ l'écart à l'indépendance se
    situe. Repère : |résidu| > 2 (≈ 5 % de risque par case) ; avec beaucoup de cases, on exige plutôt > 3."""
    t = croiser(x, y, manquants, ordre_x, ordre_y)
    attendus = effectifs_theoriques(t)
    n = t.values.sum()
    part_ligne = t.sum(axis=1) / n
    part_colonne = t.sum(axis=0) / n
    variance = attendus.mul(1 - part_ligne, axis=0).mul(1 - part_colonne, axis=1)
    return ((t - attendus) / np.sqrt(variance)).round(2)


# ---------- Mesures et tests ----------

def taille_effet(v, k):
    """Qualificatif de la force d'association. k = min(lignes, colonnes) − 1. Repères de Cohen (0,1 / 0,3 / 0,5)
    divisés par √k pour que la lecture ne dépende pas de la taille de la table."""
    if v < 0.1 / np.sqrt(k):
        return "négligeable"
    if v < 0.3 / np.sqrt(k):
        return "faible"
    if v < 0.5 / np.sqrt(k):
        return "moyenne"
    return "forte"


def _statistiques(t):
    """χ² d'indépendance et V de Cramér à partir d'une table d'effectifs (sans marges)."""
    n = t.values.sum()
    r, c = t.shape
    if r < 2 or c < 2:
        raise ValueError("Il faut au moins 2 modalités dans chaque variable")
    chi2, p, ddl, attendus = stats.chi2_contingency(t.values, correction=False)
    k = min(r, c) - 1
    v = float(np.sqrt(chi2 / (n * k)))
    # V corrigé du biais (Bergsma 2013) : évite de surestimer l'association avec peu de lignes ou beaucoup de cases
    phi2 = max(0.0, chi2 / n - (r - 1) * (c - 1) / (n - 1))
    rc, cc = r - (r - 1) ** 2 / (n - 1), c - (c - 1) ** 2 / (n - 1)
    v_corrige = float(np.sqrt(phi2 / max(min(rc, cc) - 1, 1e-12)))
    part_faibles = float((attendus < 5).mean())
    return {"n": int(n), "lignes": r, "colonnes": c, "ddl": int(ddl), "chi2": float(chi2), "p": float(p),
            "V": v, "V_corrige": v_corrige, "effet": taille_effet(v, k),
            "part_attendus_inf_5": part_faibles, "attendu_min": float(attendus.min()),
            # règle de Cochran : au moins 80 % des effectifs attendus ≥ 5 et aucun < 1
            "conditions_ok": bool(part_faibles <= 0.2 and attendus.min() >= 1)}


def test_chi2(x, y, manquants="exclure", afficher=True):
    """χ² d'indépendance (H0 : x et y sont indépendantes) + V de Cramér. Les manquants sont exclus par défaut."""
    t = croiser(x, y, manquants)
    res = _statistiques(t)
    if afficher:
        print("H0 : les deux variables sont indépendantes")
        print(f"Lignes utilisées : {ou._entier(res['n'])} (manquants : {manquants})")
        print(f"χ² = {res['chi2']:.1f} | ddl = {res['ddl']} | p-valeur = {res['p']:.3g}")
        print(f"V de Cramér = {res['V']:.3f} (corrigé : {res['V_corrige']:.3f}) → association {res['effet']}")
        print(f"Effectifs attendus < 5 : {100 * res['part_attendus_inf_5']:.1f} % des cases | minimum = {res['attendu_min']:.2f}")
        print("Conditions du χ² :", "respectées" if res["conditions_ok"] else
              "NON respectées (regrouper des modalités rares ou ne pas se fier à la p-valeur)")
        print("Décision :", "H0 rejetée (association statistiquement significative)" if res["p"] < 0.05
              else "H0 non rejetée (aucune association démontrée)")
        print("Rappel : avec plus de 100 000 lignes, un écart minime est significatif ; juger la FORCE (V), pas seulement p.")
    return res


def test_2x2(x, y, manquants="exclure", afficher=True):
    """Deux variables binaires : rapport de cotes (odds ratio), IC à 95 % et test exact de Fisher."""
    t = croiser(x, y, manquants)
    if t.shape != (2, 2):
        raise ValueError(f"Table {t.shape} : ce test exige deux variables à 2 modalités")
    (a, b), (c, d) = t.values
    if min(a, b, c, d) == 0:
        raise ValueError("Une case est vide : rapport de cotes non défini")
    odds = (a * d) / (b * c)
    erreur = np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    ic = (float(np.exp(np.log(odds) - 1.96 * erreur)), float(np.exp(np.log(odds) + 1.96 * erreur)))
    p = float(stats.fisher_exact(t.values)[1])
    if afficher:
        print(f"Cases : lignes {list(t.index)} × colonnes {list(t.columns)}")
        print(f"Rapport de cotes = {odds:.3f} | IC à 95 % = [{ic[0]:.3f} ; {ic[1]:.3f}] | p (Fisher) = {p:.3g}")
        print("Lecture : 1 = aucune association ; > 1 ou < 1 selon l'ordre des modalités ci-dessus.")
    return {"odds_ratio": float(odds), "ic95": ic, "p_fisher": p}


def taux_par_modalite(x, cible, modalite_cible="1", manquants="exclure", ordre=None):
    """Pour chaque modalité de x : effectif, nombre de `cible` = modalite_cible, taux et IC de Wilson à 95 %.
    Cas typique : x = une variable, cible = rdv, modalite_cible = "1" (taux de pénétration).
    Trié par taux décroissant, ou selon `ordre` (variable ordinale)."""
    d = _preparer(x, cible, manquants)
    global_ = (d["y"] == modalite_cible).mean()
    lignes = []
    for modalite, groupe in d.groupby("x"):
        k = int((groupe["y"] == modalite_cible).sum())
        ic = stats.binomtest(k, len(groupe)).proportion_ci(0.95, method="wilson")
        lignes.append({"modalité": modalite, "effectif": len(groupe), "positifs": k,
                       "taux_%": round(100 * k / len(groupe), 2),
                       "IC95_bas_%": round(100 * ic.low, 2), "IC95_haut_%": round(100 * ic.high, 2),
                       "écart_au_taux_global_pts": round(100 * (k / len(groupe) - global_), 2)})
    res = pd.DataFrame(lignes).set_index("modalité")
    if ordre is not None:
        res = res.loc[[m for m in ordre if m in res.index] + [m for m in res.index if m not in ordre]]
    else:
        res = res.sort_values("taux_%", ascending=False)
    print(f"Taux global : {100 * global_:.2f} % ({ou._entier(len(d))} lignes)")
    return res


def toutes_les_paires(df, colonnes=None, manquants="exclure"):
    """Teste toutes les paires de `colonnes` (par défaut les 10 catégorielles : 45 paires). Renvoie un tableau
    trié par V décroissant, avec correction de Bonferroni (le risque de faux positifs croît avec le nombre de tests)."""
    colonnes = list(colonnes) if colonnes is not None else CATEGORIELLES
    lignes = []
    for a, b in itertools.combinations(colonnes, 2):
        res = _statistiques(croiser(df[a], df[b], manquants))
        lignes.append({"x": a, "y": b, **{k: res[k] for k in
                       ("n", "ddl", "chi2", "p", "V", "V_corrige", "effet", "conditions_ok")}})
    tableau = pd.DataFrame(lignes)
    tableau["p_bonferroni"] = (tableau["p"] * len(tableau)).clip(upper=1)
    return tableau.sort_values("V", ascending=False).reset_index(drop=True)


# ---------- Graphiques (un par appel, aucun fichier image n'est créé) ----------

def carte_chaleur(x, y, mode="pourcentage_lignes", manquants="exclure", ordre_x=None, ordre_y=None, titre=None):
    """Carte de chaleur. mode : "effectifs", "pourcentage_lignes", "pourcentage_colonnes" ou "residus"."""
    if mode == "effectifs":
        valeurs, cmap, centre = croiser(x, y, manquants, ordre_x, ordre_y), "Blues", False
    elif mode == "pourcentage_lignes":
        valeurs, cmap, centre = profils(x, y, "lignes", manquants, ordre_x, ordre_y), "Blues", False
    elif mode == "pourcentage_colonnes":
        valeurs, cmap, centre = profils(x, y, "colonnes", manquants, ordre_x, ordre_y), "Blues", False
    elif mode == "residus":
        valeurs, cmap, centre = residus_standardises(x, y, manquants, ordre_x, ordre_y), "RdBu_r", True
    else:
        raise ValueError("mode inconnu")
    h, l = valeurs.shape
    fig, ax = plt.subplots(figsize=(min(max(6, 1.1 * l + 3), 20), min(max(4, 0.45 * h + 2), 24)))
    borne = np.abs(valeurs.values).max() if centre else None
    image = ax.imshow(valeurs.values, cmap=cmap, aspect="auto",
                      vmin=-borne if centre else None, vmax=borne)
    ax.set_xticks(range(l), valeurs.columns, rotation=45, ha="right")
    ax.set_yticks(range(h), valeurs.index)
    ax.set_xlabel(y.name if hasattr(y, "name") else "y")
    ax.set_ylabel(x.name if hasattr(x, "name") else "x")
    if h * l <= 150:  # au-delà, les nombres deviennent illisibles
        seuil = valeurs.values.max() / 2 if not centre else borne / 2
        for i in range(h):
            for j in range(l):
                v = valeurs.values[i, j]
                texte = ou._entier(int(v)) if mode == "effectifs" else f"{v:g}"
                fonce = abs(v) > seuil
                ax.text(j, i, texte, ha="center", va="center", fontsize=8, color="white" if fonce else "black")
    fig.colorbar(image, ax=ax, shrink=0.8)
    ax.set_title(titre or f"{x.name} × {y.name} ({mode.replace('_', ' ')})")
    ou._afficher(fig)


def barres_empilees(x, y, manquants="exclure", ordre_x=None, ordre_y=None, titre=None):
    """Barres horizontales empilées à 100 % : répartition de y dans chaque modalité de x."""
    p = profils(x, y, "lignes", manquants, ordre_x, ordre_y)
    fig, ax = plt.subplots(figsize=(10, min(max(4, 0.45 * len(p) + 2), 24)))
    p.iloc[::-1].plot(kind="barh", stacked=True, ax=ax, colormap="viridis", width=0.8)
    ax.set_xlim(0, 100)
    ax.set_xlabel(f"Répartition de {y.name} (%)")
    ax.set_ylabel(x.name)
    ax.legend(title=y.name, bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=8)
    ax.set_title(titre or f"Répartition de {y.name} selon {x.name}")
    ou._afficher(fig)


def barres_taux(x, cible, modalite_cible="1", manquants="exclure", titre=None, ordre=None):
    """Taux de `cible` = modalite_cible par modalité de x, avec intervalle de confiance, et taux global en pointillés."""
    t = taux_par_modalite(x, cible, modalite_cible, manquants, ordre)
    # ordre ordinal : première modalité en haut ; sinon le plus fort taux en haut
    t = t.iloc[::-1] if ordre is not None else t.sort_values("taux_%")
    global_ = 100 * (_preparer(x, cible, manquants)["y"] == modalite_cible).mean()
    fig, ax = plt.subplots(figsize=(10, min(max(4, 0.4 * len(t) + 2), 24)))
    erreurs = [t["taux_%"] - t["IC95_bas_%"], t["IC95_haut_%"] - t["taux_%"]]
    ax.barh(t.index, t["taux_%"], xerr=erreurs, color=ou.COULEUR, ecolor="gray", capsize=2)
    ax.axvline(global_, color="red", linestyle="--", label=f"taux global ({global_:.1f} %)")
    ax.set_xlabel(f"Part de {cible.name} = {modalite_cible} (%)")
    ax.set_ylabel(x.name)
    ax.legend()
    ax.set_title(titre or f"{cible.name} = {modalite_cible} selon {x.name}")
    ou._afficher(fig)


def carte_v(tableau, titre="V de Cramér entre variables catégorielles"):
    """Matrice des V de Cramér à partir du résultat de `toutes_les_paires`."""
    noms = sorted(set(tableau["x"]) | set(tableau["y"]), key=lambda n: CATEGORIELLES.index(n) if n in CATEGORIELLES else 99)
    m = pd.DataFrame(np.nan, index=noms, columns=noms)
    for _, r in tableau.iterrows():
        m.loc[r["x"], r["y"]] = m.loc[r["y"], r["x"]] = r["V"]
    fig, ax = plt.subplots(figsize=(9, 7))
    image = ax.imshow(m.values, cmap="Blues", vmin=0, vmax=1)
    ax.set_xticks(range(len(noms)), noms, rotation=45, ha="right")
    ax.set_yticks(range(len(noms)), noms)
    for i in range(len(noms)):
        for j in range(len(noms)):
            if not np.isnan(m.values[i, j]):
                ax.text(j, i, f"{m.values[i, j]:.2f}", ha="center", va="center", fontsize=8,
                        color="white" if m.values[i, j] > 0.5 else "black")
    fig.colorbar(image, ax=ax, shrink=0.8)
    ax.set_title(titre)
    ou._afficher(fig)


def analyser(x, y, manquants="exclure", ordre_x=None, ordre_y=None):
    """Analyse complète d'une paire : table, profils, test, résidus, puis graphiques (un par un)."""
    print(f"=== {x.name} × {y.name} ===\n")
    print("Table de contingence :")
    print(table_contingence(x, y, manquants, ordre_x, ordre_y).to_string())
    print("\nPourcentages par ligne :")
    print(profils(x, y, "lignes", manquants, ordre_x, ordre_y).to_string())
    print()
    res = test_chi2(x, y, manquants)
    carte_chaleur(x, y, "pourcentage_lignes", manquants, ordre_x, ordre_y)
    carte_chaleur(x, y, "residus", manquants, ordre_x, ordre_y)
    barres_empilees(x, y, manquants, ordre_x, ordre_y)
    return res


# ---------- Vue d'ensemble des variables catégorielles ----------

def nature(nom):
    """Nature d'une variable catégorielle du projet : nominale, ordinale ou binaire."""
    for libelle, liste in (("nominale", NOMINALES), ("ordinale", ORDINALES), ("binaire", BINAIRES)):
        if nom in liste:
            return libelle
    raise KeyError(f"{nom} n'est pas une variable catégorielle du projet")


def _modalites_courtes(valeurs, maximum=8):
    valeurs = [_libelle(v) for v in valeurs]
    return ", ".join(valeurs) if len(valeurs) <= maximum else ", ".join(valeurs[:maximum]) + f", … (+{len(valeurs) - maximum})"


def resume_variables(df, colonnes=None):
    """Une ligne par variable catégorielle : nature, modalités, manquants, mode, modalité la plus rare."""
    lignes = []
    for nom in (colonnes if colonnes is not None else CATEGORIELLES):
        x = df[nom]
        effectifs = x.value_counts()
        ordre = ORDRES.get(nom)
        modalites = ([m for m in ordre if m in set(map(_libelle, effectifs.index))] if ordre
                     else sorted(effectifs.index, key=lambda m: (isinstance(m, str), m)))
        lignes.append({
            "variable": nom, "nature": nature(nom), "modalités": len(effectifs),
            "liste des modalités": _modalites_courtes(modalites),
            "manquants": int(x.isna().sum()), "manquants_%": round(100 * x.isna().mean(), 2),
            "mode": _libelle(effectifs.index[0]), "part du mode_%": round(100 * effectifs.iloc[0] / len(x), 2),
            "modalité la plus rare": _libelle(effectifs.index[-1]), "sa part_%": round(100 * effectifs.iloc[-1] / len(x), 3),
        })
    return pd.DataFrame(lignes).set_index("variable")


def modalites_par_variable(df, colonnes=None, maximum=12):
    """Effectifs de chaque modalité, pour les variables qui en ont au plus `maximum` (manquants inclus).
    Les autres (par exemple `dept`) sont signalées à part, car la liste serait illisible."""
    lignes, trop_longues = [], []
    for nom in (colonnes if colonnes is not None else CATEGORIELLES):
        x = df[nom]
        if x.nunique() > maximum:
            trop_longues.append(nom)
            continue
        e = ou._effectifs(x.map(lambda v: v if pd.isna(v) else _libelle(v)), ORDRES.get(nom))
        for modalite, n in e.items():
            lignes.append({"variable": nom, "modalité": modalite, "effectif": int(n), "fréquence_%": round(100 * n / len(x), 2)})
    return pd.DataFrame(lignes).set_index(["variable", "modalité"]), trop_longues


def types_des_paires(colonnes=None):
    """Nombre de paires par combinaison de natures (nominale × nominale, etc.) et liste des paires avec `rdv`."""
    colonnes = list(colonnes) if colonnes is not None else CATEGORIELLES
    paires = list(itertools.combinations(colonnes, 2))
    types = pd.Series([" × ".join(sorted((nature(a), nature(b)))) for a, b in paires]).value_counts()
    types.loc["Total"] = len(paires)
    avec_rdv = [(a, b) for a, b in paires if "rdv" in (a, b)]
    return types.rename("paires").to_frame(), avec_rdv


# ---------- Méthodes par type de paire ----------
# Le type de paire est donné par les natures des deux variables : voir `nature` et `types_des_paires`.

def type_paire(a, b):
    """Type d'une paire de variables catégorielles, par exemple « binaire × nominale »."""
    return " × ".join(sorted((nature(a), nature(b))))


def _rangs(x):
    """Rang (1, 2, 3…) de chaque modalité d'une variable ordinale, selon `ORDRES`. Les manquants restent NaN."""
    if x.name not in ORDRES:
        raise KeyError(f"{x.name} n'a pas d'ordre défini dans ORDRES")
    rang = {m: i + 1 for i, m in enumerate(ORDRES[x.name])}
    r = x.map(lambda v: np.nan if pd.isna(v) else rang[_libelle(v)])
    if r.isna().sum() > x.isna().sum():
        raise ValueError(f"Modalités de {x.name} absentes de ORDRES")
    return r


def _ordre(x):
    return ORDRES.get(x.name)


def _paire_rangs(x, y):
    """Deux variables ordinales converties en rangs, lignes complètes seulement."""
    d = pd.DataFrame({"x": _rangs(x), "y": _rangs(y)}).dropna()
    return d["x"], d["y"]


def gamma_goodman_kruskal(x, y, manquants="exclure"):
    """Gamma de Goodman et Kruskal entre deux variables ordinales : (C − D) / (C + D), où C et D sont les nombres de
    paires d'individus concordantes et discordantes (les égalités sont ignorées). De −1 à 1."""
    t = croiser(x, y, manquants, ORDRES[x.name], ORDRES[y.name]).values.astype(float)
    # pour chaque case : somme des cases situées strictement en bas à droite (concordantes) et en bas à gauche
    bas_droite = np.zeros_like(t)
    bas_gauche = np.zeros_like(t)
    for i in range(t.shape[0] - 1):
        for j in range(t.shape[1]):
            bas_droite[i, j] = t[i + 1:, j + 1:].sum()
            bas_gauche[i, j] = t[i + 1:, :j].sum()
    concordantes, discordantes = float((t * bas_droite).sum()), float((t * bas_gauche).sum())
    return (concordantes - discordantes) / (concordantes + discordantes)


def test_tendance(x, cible, modalite_cible="1", manquants="exclure", afficher=True):
    """Test de tendance de Cochran-Armitage : le taux de `cible` = modalite_cible augmente-t-il (ou diminue-t-il)
    régulièrement avec le rang de x (variable ordinale) ? H0 : le taux est le même à tous les niveaux."""
    d = _preparer(x, cible, manquants)
    rang = {m: i + 1 for i, m in enumerate(ORDRES[x.name])}
    d["s"] = d["x"].map(rang)
    d = d.dropna(subset=["s"])
    d["succes"] = (d["y"] == modalite_cible).astype(int)
    g = d.groupby("s")["succes"].agg(["sum", "count"])
    n, p = g["count"].sum(), g["sum"].sum() / g["count"].sum()
    s = g.index.values.astype(float)
    t = float((s * (g["sum"] - g["count"] * p)).sum())
    variance = p * (1 - p) * (float((g["count"] * s ** 2).sum()) - float((g["count"] * s).sum()) ** 2 / n)
    z = t / np.sqrt(variance)
    p_valeur = float(2 * stats.norm.sf(abs(z)))
    if afficher:
        print("H0 : le taux de", cible.name, "=", modalite_cible, f"est identique à tous les niveaux de {x.name}")
        print(f"Z = {z:.3f} | p-valeur = {p_valeur:.3g} | sens : "
              + ("le taux augmente avec le rang" if z > 0 else "le taux diminue avec le rang"))
    return {"Z": float(z), "p": p_valeur}


def test_kruskal(x_nominale, y_ordinale, manquants="exclure", afficher=True):
    """Kruskal-Wallis : la variable ordinale (convertie en rangs) est-elle distribuée pareil dans toutes les modalités
    de la variable nominale ? H0 : oui. ε² = H / (n − 1) mesure la force (0 à 1)."""
    d = pd.DataFrame({"x": x_nominale.map(lambda v: v if pd.isna(v) else _libelle(v)), "r": _rangs(y_ordinale)})
    d = d.dropna() if manquants == "exclure" else d
    groupes = [g["r"].values for _, g in d.groupby("x") if len(g) > 0]
    h, p = stats.kruskal(*groupes)
    n = len(d)
    eps2 = float(h / (n - 1))
    resume = d.groupby("x")["r"].agg(["count", "median", "mean"]).rename(
        columns={"count": "effectif", "median": "rang médian", "mean": "rang moyen"}).round(2)
    if afficher:
        print(f"H0 : {y_ordinale.name} est distribuée de la même façon dans toutes les modalités de {x_nominale.name}")
        print(f"H = {h:.1f} | ddl = {len(groupes) - 1} | p-valeur = {p:.3g} | ε² = {eps2:.4f}")
        print("Repères usuels de ε² (à confirmer) : 0,01 faible ; 0,06 moyen ; 0,14 fort")
    return {"H": float(h), "p": float(p), "epsilon2": eps2, "resume": resume.sort_values("rang moyen", ascending=False)}


def _correlations_rangs(x, y):
    xr, yr = _paire_rangs(x, y)
    rho = stats.spearmanr(xr, yr)
    tau = stats.kendalltau(xr, yr, variant="b")
    return {"n": len(xr), "spearman": float(rho.statistic), "p_spearman": float(rho.pvalue),
            "kendall_tau_b": float(tau.statistic), "p_kendall": float(tau.pvalue)}


def risque_relatif(x, y, modalite_cible="1", manquants="exclure", afficher=True):
    """Deux variables binaires : taux de y = modalite_cible dans chaque modalité de x, différence de taux et
    rapport de taux (risque relatif) avec IC à 95 %. Complète `test_2x2` (rapport de cotes)."""
    t = croiser(x, y, manquants)
    if t.shape != (2, 2):
        raise ValueError(f"Table {t.shape} : ce calcul exige deux variables à 2 modalités")
    if modalite_cible not in t.columns:
        raise ValueError(f"{modalite_cible} n'est pas une modalité de {y.name} : {list(t.columns)}")
    ligne0, ligne1 = t.iloc[0], t.iloc[1]
    k0, k1 = ligne0[modalite_cible], ligne1[modalite_cible]
    n0, n1 = ligne0.sum(), ligne1.sum()
    p0, p1 = k0 / n0, k1 / n1
    rr = p1 / p0
    erreur = np.sqrt(1 / k1 - 1 / n1 + 1 / k0 - 1 / n0)
    ic = (float(np.exp(np.log(rr) - 1.96 * erreur)), float(np.exp(np.log(rr) + 1.96 * erreur)))
    if afficher:
        print(f"Taux de {y.name} = {modalite_cible} : {100 * p0:.2f} % si {x.name} = {t.index[0]} ; "
              f"{100 * p1:.2f} % si {x.name} = {t.index[1]}")
        print(f"Différence = {100 * (p1 - p0):+.2f} points | rapport de taux = {rr:.3f} (IC à 95 % : {ic[0]:.3f} ; {ic[1]:.3f})")
    return {"taux_ligne0": float(p0), "taux_ligne1": float(p1), "difference": float(p1 - p0),
            "rapport_taux": float(rr), "ic95": ic}


def analyser_nominale_nominale(x, y, manquants="exclure"):
    """Nominale × nominale : table, profils, χ², V de Cramér, résidus, cartes de chaleur et barres empilées."""
    return analyser(x, y, manquants)


def analyser_nominale_ordinale(x_nominale, y_ordinale, manquants="exclure"):
    """Nominale × ordinale : comme nominale × nominale (χ², V, qui IGNORENT l'ordre) + Kruskal-Wallis qui l'utilise
    (rang de l'ordinale selon la modalité nominale)."""
    print(f"=== {x_nominale.name} (nominale) × {y_ordinale.name} (ordinale) ===\n")
    ordre_y = _ordre(y_ordinale)
    print(table_contingence(x_nominale, y_ordinale, manquants, None, ordre_y).to_string())
    print()
    res = test_chi2(x_nominale, y_ordinale, manquants)
    print()
    kw = test_kruskal(x_nominale, y_ordinale, manquants)
    print("\nRang de", y_ordinale.name, "selon", x_nominale.name, "(1 = première modalité de l'ordre) :")
    print(kw["resume"].to_string())
    barres_empilees(x_nominale, y_ordinale, manquants, None, ordre_y)
    carte_chaleur(x_nominale, y_ordinale, "residus", manquants, None, ordre_y)
    return {"chi2": res, "kruskal": {k: v for k, v in kw.items() if k != "resume"}}


def analyser_binaire_nominale(x_nominale, y_binaire, modalite_cible="1", manquants="exclure"):
    """Binaire × nominale : taux de la binaire dans chaque modalité (IC), χ², V, résidus, barres de taux."""
    print(f"=== {x_nominale.name} (nominale) × {y_binaire.name} (binaire) ===\n")
    print(table_contingence(x_nominale, y_binaire, manquants).to_string())
    print()
    taux = taux_par_modalite(x_nominale, y_binaire, modalite_cible, manquants)
    print(taux.to_string())
    print()
    res = test_chi2(x_nominale, y_binaire, manquants)
    barres_taux(x_nominale, y_binaire, modalite_cible, manquants)
    carte_chaleur(x_nominale, y_binaire, "residus", manquants)
    return res


def analyser_binaire_ordinale(x_ordinale, y_binaire, modalite_cible="1", manquants="exclure"):
    """Binaire × ordinale : taux par niveau (dans l'ordre), test de tendance de Cochran-Armitage (utilise l'ordre),
    corrélations de rang (Spearman, Kendall τ-b) et χ², V (qui ignorent l'ordre)."""
    print(f"=== {x_ordinale.name} (ordinale) × {y_binaire.name} (binaire) ===\n")
    ordre = _ordre(x_ordinale)
    print(table_contingence(x_ordinale, y_binaire, manquants, ordre).to_string())
    print()
    print(taux_par_modalite(x_ordinale, y_binaire, modalite_cible, manquants, ordre).to_string())
    print()
    tendance = test_tendance(x_ordinale, y_binaire, modalite_cible, manquants)
    print()
    d = pd.DataFrame({"x": _rangs(x_ordinale), "y": (y_binaire.map(lambda v: np.nan if pd.isna(v) else int(_libelle(v) == modalite_cible)))}).dropna()
    tau = stats.kendalltau(d["x"], d["y"], variant="b")
    rho = stats.spearmanr(d["x"], d["y"])
    print(f"Kendall τ-b = {tau.statistic:.4f} (p = {tau.pvalue:.3g}) | Spearman ρ = {rho.statistic:.4f} (p = {rho.pvalue:.3g})")
    print()
    res = test_chi2(x_ordinale, y_binaire, manquants)
    barres_taux(x_ordinale, y_binaire, modalite_cible, manquants, ordre=ordre)
    return {"chi2": res, "tendance": tendance, "kendall_tau_b": float(tau.statistic), "spearman": float(rho.statistic)}


def analyser_ordinale_ordinale(x, y, manquants="exclure"):
    """Ordinale × ordinale : corrélations de rang (Spearman, Kendall τ-b), gamma de Goodman-Kruskal, puis χ² et V
    (qui ignorent l'ordre), cartes de chaleur en respectant l'ordre."""
    print(f"=== {x.name} (ordinale) × {y.name} (ordinale) ===\n")
    ordre_x, ordre_y = _ordre(x), _ordre(y)
    print(table_contingence(x, y, manquants, ordre_x, ordre_y).to_string())
    print()
    c = _correlations_rangs(x, y)
    g = gamma_goodman_kruskal(x, y, manquants)
    print(f"Lignes utilisées : {ou._entier(c['n'])}")
    print(f"Spearman ρ = {c['spearman']:.4f} (p = {c['p_spearman']:.3g}) | Kendall τ-b = {c['kendall_tau_b']:.4f} "
          f"(p = {c['p_kendall']:.3g}) | gamma = {g:.4f}")
    print("Lecture : de −1 (ordres opposés) à +1 (même ordre) ; 0 = pas de lien monotone.")
    print()
    res = test_chi2(x, y, manquants)
    carte_chaleur(x, y, "pourcentage_lignes", manquants, ordre_x, ordre_y)
    carte_chaleur(x, y, "residus", manquants, ordre_x, ordre_y)
    return {"chi2": res, **c, "gamma": g}


def analyser_binaire_binaire(x, y, manquants="exclure"):
    """Binaire × binaire : table, taux, risque relatif, rapport de cotes et Fisher, χ² (V = coefficient φ)."""
    print(f"=== {x.name} (binaire) × {y.name} (binaire) ===\n")
    print(table_contingence(x, y, manquants).to_string())
    print()
    print(profils(x, y, "lignes", manquants).to_string())
    print()
    rr = risque_relatif(x, y, "1", manquants)
    print()
    rc = test_2x2(x, y, manquants)
    print()
    res = test_chi2(x, y, manquants)
    barres_taux(x, y, "1", manquants)
    return {"chi2": res, "risque_relatif": rr, "cotes": rc}


def _orienter(x, y):
    """Place les variables dans le sens attendu par chaque méthode : la nominale en x pour nominale × ordinale
    et binaire × nominale ; l'ordinale en x pour binaire × ordinale ; `rdv` en y pour binaire × binaire ; la variable
    qui a le plus de modalités en x pour nominale × nominale (tables plus lisibles)."""
    type_ = type_paire(x.name, y.name)
    if type_ in ("nominale × ordinale", "binaire × nominale"):
        return (x, y) if nature(x.name) == "nominale" else (y, x)
    if type_ == "binaire × ordinale":
        return (x, y) if nature(x.name) == "ordinale" else (y, x)
    if type_ == "binaire × binaire":
        return (y, x) if x.name == "rdv" else (x, y)
    if type_ == "nominale × nominale":
        return (x, y) if x.nunique() >= y.nunique() else (y, x)
    return x, y


def analyser_paire(x, y, manquants="exclure"):
    """Choisit la méthode selon les natures de x et y (d'après leur nom), oriente les variables (voir `_orienter`)
    et lance l'analyse complète : tables, mesures, tests et graphiques."""
    type_ = type_paire(x.name, y.name)
    x, y = _orienter(x, y)
    methode = {"nominale × nominale": analyser_nominale_nominale, "nominale × ordinale": analyser_nominale_ordinale,
               "binaire × nominale": analyser_binaire_nominale, "binaire × ordinale": analyser_binaire_ordinale,
               "ordinale × ordinale": analyser_ordinale_ordinale, "binaire × binaire": analyser_binaire_binaire}[type_]
    return methode(x, y, manquants=manquants)


def paires_du_type(type_, colonnes=None):
    """Liste des paires (a, b) d'un type donné, dans l'ordre de `CATEGORIELLES`."""
    colonnes = list(colonnes) if colonnes is not None else CATEGORIELLES
    return [(a, b) for a, b in itertools.combinations(colonnes, 2) if type_paire(a, b) == type_]


def synthese_type(df, type_, manquants="exclure"):
    """Une ligne par paire du type : lignes utilisées, χ², V, p, conditions, et la mesure propre au type
    (ε² de Kruskal, tendance de Cochran-Armitage, Spearman/Kendall/gamma, rapport de taux et de cotes)."""
    lignes = []
    for a, b in paires_du_type(type_):
        x, y = _orienter(df[a], df[b])
        res = _statistiques(croiser(x, y, manquants))
        ligne = {"x": x.name, "y": y.name, "n": res["n"], "V": round(res["V"], 3), "effet": res["effet"],
                 "p_chi2": res["p"], "conditions_chi2": res["conditions_ok"]}
        if type_ == "nominale × ordinale":
            k = test_kruskal(x, y, manquants, afficher=False)
            ligne.update({"epsilon2": round(k["epsilon2"], 4), "p_kruskal": k["p"]})
        elif type_ == "binaire × nominale":
            taux = _preparer(x, y, manquants).groupby("x")["y"].apply(lambda v: (v == "1").mean() * 100)
            ligne.update({"taux_min_%": round(taux.min(), 2), "taux_max_%": round(taux.max(), 2)})
        elif type_ == "binaire × ordinale":
            tendance = test_tendance(x, y, "1", manquants, afficher=False)
            d = pd.DataFrame({"x": _rangs(x), "y": y.map(lambda v: np.nan if pd.isna(v) else int(_libelle(v) == "1"))}).dropna()
            ligne.update({"Z_tendance": round(tendance["Z"], 2), "p_tendance": tendance["p"],
                          "tau_b": round(float(stats.kendalltau(d["x"], d["y"], variant="b").statistic), 4)})
        elif type_ == "ordinale × ordinale":
            c = _correlations_rangs(x, y)
            ligne.update({"spearman": round(c["spearman"], 4), "tau_b": round(c["kendall_tau_b"], 4),
                          "gamma": round(gamma_goodman_kruskal(x, y, manquants), 4)})
        elif type_ == "binaire × binaire":
            rr = risque_relatif(x, y, "1", manquants, afficher=False)
            rc = test_2x2(x, y, manquants, afficher=False)
            ligne.update({"rapport_taux": round(rr["rapport_taux"], 3), "rapport_cotes": round(rc["odds_ratio"], 3),
                          "p_fisher": rc["p_fisher"]})
        lignes.append(ligne)
    return pd.DataFrame(lignes).sort_values("V", ascending=False).reset_index(drop=True)
