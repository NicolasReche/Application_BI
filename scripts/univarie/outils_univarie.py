# Fonctions communes à l'analyse univariée : elles calculent et dessinent,
# l'interprétation reste dans le notebook de chaque variable.
# Aide : code produit avec Claude Code (IA), 26/11/2026
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

RACINE = Path(__file__).resolve().parent.parent.parent  # fichier rangé dans scripts/univarie/
COULEUR = "#1f4e79"


def charger_donnees():
    """Charge le fichier d'origine (jamais modifié)."""
    return pd.read_csv(RACINE / "DATA" / "base_prospect.csv", encoding="latin-1")


def _entier(n):
    return f"{n:,}".replace(",", " ")


def _afficher(fig):
    """Affiche la figure dans le notebook (aucun fichier image n'est créé)."""
    fig.tight_layout()
    plt.show()


def description(x):
    """Informations utiles pour discuter la nature et le codage."""
    print("Type pandas           :", x.dtype)
    print("Nombre de valeurs     :", _entier(len(x)))
    print("Valeurs manquantes    :", _entier(int(x.isna().sum())), f"({100 * x.isna().mean():.2f} %)")
    print("Valeurs distinctes    :", _entier(x.nunique()))


# ---------- Variables catégorielles ----------

def _effectifs(x, ordre=None):
    """Effectifs triés par fréquence, ou selon `ordre` (variable ordinale). Les manquants sont gardés."""
    effectifs = x.value_counts(dropna=False)
    if ordre is not None:
        presentes = set(x.dropna().unique())
        oubliees = presentes - set(ordre)
        if oubliees:
            raise ValueError(f"Modalités absentes de `ordre` : {oubliees}")
        index = list(ordre) + ([float("nan")] if x.isna().any() else [])
        effectifs = effectifs.reindex(index, fill_value=0)
    effectifs.index = ["(manquant)" if pd.isna(m) else str(m) for m in effectifs.index]
    return effectifs


def tableau_categoriel(x, ordre=None):
    """Affiche le mode et renvoie le tableau d'effectifs et de fréquences (manquants inclus)."""
    effectifs = _effectifs(x, ordre)
    tableau = pd.DataFrame({"effectif": effectifs, "frequence_%": (100 * effectifs / len(x)).round(2)})
    tableau.loc["Total"] = [len(x), 100.0]
    print("Mode :", ", ".join(map(str, x.mode())))
    return tableau.astype({"effectif": int})


def barres(x, titre, nom_axe, ordre=None):
    """Diagramme en barres ; horizontal si les libellés sont longs."""
    effectifs = _effectifs(x, ordre)
    if len(effectifs) > 20:  # trop de modalités pour étiqueter chaque barre
        fig, ax = plt.subplots(figsize=(18, 5.5))
        ax.bar(effectifs.index, effectifs.values, color=COULEUR)
        ax.tick_params(axis="x", labelrotation=90, labelsize=7)
        ax.margins(x=0.005)
        ax.set_xlabel(nom_axe)
        ax.set_ylabel("Nombre d'entreprises")
        ax.set_title(titre)
        ax.spines[["top", "right"]].set_visible(False)
        _afficher(fig)
        return
    horizontal =max(map(len, effectifs.index)) > 12
    etiquettes = [f"{_entier(n)} ({100 * n / len(x):.1f} %)" for n in effectifs]
    if horizontal:
        fig, ax = plt.subplots(figsize=(11, max(4, 0.55 * len(effectifs) + 1.5)))
        dessin = ax.barh(effectifs.index, effectifs.values, color=COULEUR)
        ax.invert_yaxis()
        ax.set_xlim(0, effectifs.max() * 1.2)
        ax.set_xlabel("Nombre d'entreprises")
        ax.set_ylabel(nom_axe)
    else:
        fig, ax = plt.subplots(figsize=(11, 5.5))
        dessin = ax.bar(effectifs.index, effectifs.values, color=COULEUR)
        etiquettes = [e.replace(" (", chr(10) + "(") for e in etiquettes]
        ax.set_ylim(0, effectifs.max() * 1.15)
        ax.set_xlabel(nom_axe)
        ax.set_ylabel("Nombre d'entreprises")
    ax.bar_label(dessin, labels=etiquettes, padding=3, fontsize=9)
    ax.set_title(titre)
    ax.spines[["top", "right"]].set_visible(False)
    _afficher(fig)


def concentration(x, seuil_rare=0.01):
    """Distribution parmi les valeurs renseignées : concentration et proximité avec l'uniforme.

    - écart à l'uniforme : ½ ∑ |pᵢ − 1/k| (part des entreprises à déplacer pour obtenir l'uniforme) ;
    - entropie normalisée : H / ln(k) (1 = uniforme, proche de 0 = très concentrée) ;
    - modalité rare : fréquence inférieure à `seuil_rare` (seuil choisi par convention).
    """
    p = x.dropna().value_counts(normalize=True)
    k = len(p)
    rares = p[p < seuil_rare]
    print("Modalités (k)                    :", k)
    print(f"Fréquence sous l'uniforme (1/k)  : {100 / k:.2f} %")
    print(f"Modalité dominante               : {p.index[0]} ({100 * p.iloc[0]:.2f} %)")
    print(f"Modalité la moins fréquente      : {p.index[-1]} ({100 * p.iloc[-1]:.2f} %)")
    if k > 3:
        print(f"Part des 3 premières             : {100 * p.iloc[:3].sum():.2f} %")
    print(f"Écart à l'uniforme               : {100 * 0.5 * (p - 1 / k).abs().sum():.1f} %")
    print(f"Entropie normalisée (0 à 1)      : {-(p * np.log(p)).sum() / np.log(k):.3f}")
    print(f"Modalités rares (< {100 * seuil_rare:.0f} %)          : {len(rares)}", list(rares.index))


def bernoulli(x):
    """Variable binaire codée '0'/'1' : paramètre p estimé sur les valeurs renseignées."""
    v = x.dropna().astype(int)
    p = v.mean()
    print("Valeurs renseignées     :", _entier(len(v)), "| manquantes :", _entier(int(x.isna().sum())))
    print(f"p = P(X = 1)            : {p:.4f}")
    print(f"Variance p(1 − p)       : {p * (1 - p):.4f}")
    print(f"Rapport des 0 aux 1     : {(1 - p) / p:.2f} pour 1")


def frequences_cumulees(x, ordre):
    """Variable ordinale : fréquences cumulées et classe médiane, hors valeurs manquantes."""
    effectifs = x.dropna().value_counts().reindex(ordre, fill_value=0)
    frequences = 100 * effectifs / effectifs.sum()
    cumul = frequences.cumsum()
    print("Classe médiane :", cumul.index[cumul >= 50][0],
          f"| manquants exclus : {_entier(int(x.isna().sum()))}")
    return pd.DataFrame({"effectif": effectifs, "frequence_%": frequences.round(2),
                         "cumul_%": cumul.round(2)})


# ---------- Tests statistiques ----------
# Un test peut rejeter une loi ; ne pas la rejeter ne la prouve pas. Seuil utilisé : 5 %.

def test_uniforme(x):
    """χ² d'ajustement. H0 : toutes les modalités observées ont la même probabilité (hors manquants)."""
    effectifs = x.dropna().value_counts()
    n, k = effectifs.sum(), len(effectifs)
    resultat = stats.chisquare(effectifs.values)
    print("H0 : loi uniforme sur les modalités")
    print(f"χ² = {resultat.statistic:.1f} | ddl = {k - 1} | p-valeur = {resultat.pvalue:.3g}")
    print("Effectif théorique par modalité :", _entier(round(n / k)), "(condition ≥ 5)")
    print(f"Taille de l'écart, w de Cohen = {np.sqrt(resultat.statistic / n):.3f} "
          "(repères usuels : 0,1 faible ; 0,3 moyen ; 0,5 fort)")
    print("Décision :", "H0 rejetée" if resultat.pvalue < 0.05 else "H0 non rejetée")


def test_binaire(x):
    """Test binomial exact. H0 : p = 0,5 (classes équilibrées). Ne teste pas la loi de Bernoulli."""
    v = x.dropna().astype(int)
    resultat = stats.binomtest(int(v.sum()), len(v), 0.5)
    ic = resultat.proportion_ci(0.95)
    print("H0 : p = 0,5")
    print(f"p observé = {v.mean():.4f} | IC à 95 % = [{ic.low:.4f} ; {ic.high:.4f}] | p-valeur = {resultat.pvalue:.3g}")
    print("Décision :", "H0 rejetée" if resultat.pvalue < 0.05 else "H0 non rejetée")


def test_normalite(x):
    """H0 : les valeurs suivent une loi normale (D'Agostino-Pearson et Anderson-Darling)."""
    v = x.dropna().to_numpy(dtype=float)
    dp = stats.normaltest(v)
    ad = stats.anderson(v, dist="norm")
    seuil = ad.critical_values[list(ad.significance_level).index(5.0)]
    print(f"D'Agostino-Pearson : K² = {dp.statistic:.1f} | p-valeur = {dp.pvalue:.3g}")
    print(f"Anderson-Darling   : A² = {ad.statistic:.1f} | valeur critique à 5 % = {seuil:.3f}")
    print("Décision :", "normalité rejetée" if ad.statistic > seuil and dp.pvalue < 0.05
          else "à examiner : au moins un test ne rejette pas")


def comparer_lois(x):
    """Normale, log-normale et exponentielle sur les mêmes données : les valeurs strictement positives.

    A² (Anderson-Darling) à comparer à sa valeur critique : au-dessus, la loi est rejetée.
    D = distance de Kolmogorov-Smirnov à la loi ajustée (plus petite = plus proche). Sa p-valeur
    n'est pas utilisée : elle serait fausse avec des paramètres estimés sur les mêmes données.
    """
    v = x.dropna().to_numpy(dtype=float)
    v = v[v > 0]
    logs = np.log(v)
    essais = {
        "normale": (v, "norm", stats.norm(v.mean(), v.std(ddof=1)).cdf, v),
        "log-normale": (logs, "norm", stats.norm(logs.mean(), logs.std(ddof=1)).cdf, logs),
        "exponentielle": (v, "expon", stats.expon(scale=v.mean()).cdf, v),
    }
    lignes = {}
    for nom, (donnees, famille, repartition, echantillon) in essais.items():
        ad = stats.anderson(donnees, dist=famille)
        seuil = ad.critical_values[list(ad.significance_level).index(5.0)]
        lignes[nom] = {"A²": round(float(ad.statistic), 1), "critique 5 %": float(seuil),
                       "rejetée": "oui" if ad.statistic > seuil else "non",
                       "distance D": round(float(stats.kstest(echantillon, repartition).statistic), 4)}
    tableau = pd.DataFrame(lignes).T
    print("Valeurs testées :", _entier(len(v)), "(valeurs > 0 uniquement)")
    print("Loi la plus proche (plus petit D) :", min(lignes, key=lambda n: lignes[n]["distance D"]))
    return tableau


def _ajuster_puissance(triees, candidats):
    """Choisit x_min (parmi `candidats`) qui minimise D ; α par maximum de vraisemblance."""
    meilleur = None
    for xmin in candidats:
        queue = triees[np.searchsorted(triees, xmin):]
        m = len(queue)
        if m < 100 or queue[-1] <= xmin:
            continue
        somme = np.log(queue / xmin).sum()
        alpha = 1 + m / somme
        theorique = 1 - (queue / xmin) ** (1 - alpha)
        rang = np.arange(m)
        d = max(np.max((rang + 1) / m - theorique), np.max(theorique - rang / m))
        if meilleur is None or d < meilleur[0]:
            meilleur = (d, xmin, alpha, m)
    return meilleur


def test_loi_puissance(x, repetitions=200, graine=0):
    """Loi de puissance sur la queue, méthode de Clauset, Shalizi et Newman (2009), implémentée ici.

    Source : « Power-law distributions in empirical data », SIAM Review 51(4).
    H0 : au-delà de x_min, les valeurs suivent une loi de puissance. p-valeur par bootstrap ;
    la loi est rejetée si p ≤ 0,1 (convention des auteurs). x_min est cherché sur une grille de
    quantiles et la version continue est utilisée (approximation pour les variables entières).
    """
    v = np.sort(x.dropna().to_numpy(dtype=float))
    v = v[v > 0]
    niveaux = np.linspace(0.5, 0.999, 60)
    d, xmin, alpha, m = _ajuster_puissance(v, np.unique(np.quantile(v, niveaux)))
    corps, n = v[v < xmin], len(v)
    alea = np.random.default_rng(graine)
    depassements = 0
    for _ in range(repetitions):
        n_queue = alea.binomial(n, m / n)
        queue = xmin * (1 - alea.random(n_queue)) ** (-1 / (alpha - 1))
        simule = np.sort(np.concatenate([queue, alea.choice(corps, n - n_queue)]))
        depassements += _ajuster_puissance(simule, np.unique(np.quantile(simule, niveaux)))[0] >= d
    p = depassements / repetitions
    print(f"x_min = {xmin:.4g} | α = {alpha:.2f} | queue : {_entier(m)} valeurs ({100 * m / n:.1f} % des valeurs > 0)")
    print(f"D = {d:.4f} | p-valeur bootstrap = {p:.3f} ({repetitions} répétitions, graine {graine})")
    print("Décision :", "loi de puissance rejetée sur la queue" if p <= 0.1
          else "loi de puissance non rejetée sur la queue (plausible, non prouvée)")


# ---------- Variables numériques ----------

def tableau_numerique(x):
    """Statistiques descriptives, calculées sur les valeurs présentes."""
    v = x.dropna()
    q = v.quantile([0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99])
    ecart = q[0.75] - q[0.25]
    hors = (v < q[0.25] - 1.5 * ecart) | (v > q[0.75] + 1.5 * ecart)
    mode = v.mode().iloc[0]
    valeurs = {
        "effectif présent": len(v), "manquants": int(x.isna().sum()),
        "moyenne": v.mean(), "écart-type": v.std(),
        "min": v.min(), "P1": q[0.01], "P5": q[0.05], "Q1": q[0.25], "médiane": q[0.5],
        "Q3": q[0.75], "P95": q[0.95], "P99": q[0.99], "max": v.max(),
        "écart interquartile": ecart, "mode (le premier)": mode,
        "occurrences du mode": (v == mode).sum(),
        "asymétrie": v.skew(), "aplatissement (excès)": v.kurt(),
        "valeurs négatives": (v < 0).sum(), "valeurs nulles": (v == 0).sum(),
        "hors règle 1,5 × EIQ": hors.sum(),
    }
    # texte déjà formaté : les comptages restent des entiers à l'affichage
    textes = {k: f"{n:.4f}" if isinstance(n, float) else str(int(n)) for k, n in valeurs.items()}
    return pd.DataFrame({"valeur": pd.Series(textes)})


def _classes(v, classes):
    """Une classe par entier si l'étendue est petite : évite de faux pics dus au découpage."""
    if (v % 1 == 0).all() and v.max() - v.min() <= 200:
        return np.arange(v.min() - 0.5, v.max() + 1.5)
    return classes


def _figure(titre, nom_axe_x="", nom_axe_y="", taille=(10, 5.5)):
    """Crée une figure avec un seul graphique."""
    fig, ax = plt.subplots(figsize=taille)
    ax.set_title(titre)
    ax.set_xlabel(nom_axe_x)
    ax.set_ylabel(nom_axe_y)
    return fig, ax


def distribution(x, titre, nom_axe, classes=50, log_effectifs=False):
    """Trois graphiques affichés un par un : histogramme, boîte à moustaches, QQ-plot.

    Aucune valeur n'est retirée. `log_effectifs=True` rend visibles les classes rares.
    Le QQ-plot ne teste que la normalité ; les autres lois sont à examiner dans le notebook.
    """
    v = x.dropna()
    fig, ax = _figure(f"{titre} : histogramme", nom_axe,
                      "Nombre d'entreprises" + (" (échelle log)" if log_effectifs else ""))
    ax.hist(v, bins=_classes(v, classes), color=COULEUR, edgecolor="white")
    if log_effectifs:
        ax.set_yscale("log")
    _afficher(fig)

    fig, ax = _figure(f"{titre} : boîte à moustaches", nom_axe, taille=(10, 3.8))
    ax.boxplot(v, orientation="horizontal", widths=0.5)
    ax.set_yticks([])
    _afficher(fig)

    fig, ax = _figure(f"{titre} : QQ-plot (loi normale)", taille=(8, 6))
    stats.probplot(v, dist="norm", plot=ax)
    ax.set_title(f"{titre} : QQ-plot (loi normale)")
    ax.set_xlabel("Quantiles théoriques")
    ax.set_ylabel("Quantiles observés")
    _afficher(fig)


def forme_distribution(x, titre, nom_axe):
    """Aide à identifier le type de distribution (aucune donnée n'est modifiée).

    Trois graphiques affichés un par un :
    1. zoom entre les 1er et 99e centiles (affichage seulement) ;
    2. log10 des valeurs strictement positives, comparé à une loi normale (test visuel du log-normal) ;
    3. P(X >= x) en échelles log-log : une loi de puissance y dessine une droite (au moins dans la queue).
    """
    v = x.dropna()
    bas, haut = v.quantile([0.01, 0.99])
    positives = np.sort(v[v > 0].to_numpy(dtype=float))
    logs = np.log10(positives)

    centre = v[(v >= bas) & (v <= haut)]
    fig, ax = _figure(f"{titre} : zoom P1–P99 ({100 * len(centre) / len(v):.1f} % des valeurs)",
                      nom_axe, "Nombre d'entreprises")
    ax.hist(centre, bins=_classes(centre, 50), color=COULEUR, edgecolor="white")
    _afficher(fig)

    fig, ax = _figure(f"{titre} : log10 des valeurs > 0", f"log10({nom_axe})", "Densité")
    ax.hist(logs, bins=50, density=True, color=COULEUR, edgecolor="white")
    grille = np.linspace(logs.min(), logs.max(), 300)
    ax.plot(grille, stats.norm.pdf(grille, logs.mean(), logs.std()), color="red", label="loi normale ajustée")
    ax.legend(fontsize=9)
    _afficher(fig)

    valeurs, debut = np.unique(positives, return_index=True)
    fig, ax = _figure(f"{titre} : P(X ≥ x), échelles log-log (valeurs > 0)", nom_axe, "P(X ≥ x)", taille=(8, 6))
    ax.loglog(valeurs, 1 - debut / len(positives), ".", color=COULEUR, markersize=4)
    _afficher(fig)

    exclues = int((v <= 0).sum())
    print(f"Valeurs <= 0 absentes des graphiques log10 et log-log : {_entier(exclues)} ({100 * exclues / len(v):.1f} %)")
    print(f"log10 des valeurs > 0 : asymétrie = {stats.skew(logs):.2f}, "
          f"aplatissement (excès) = {stats.kurtosis(logs):.2f}  (loi normale : 0 et 0)")
