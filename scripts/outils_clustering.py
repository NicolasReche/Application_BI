# Typologie des entreprises (classification non supervisée) : préparation, K-means, CAH de Ward, profils.
# Aide : script produit avec Claude Code (IA), 08/12/2026
# code_cr, dept et rdv ne servent JAMAIS à construire les groupes (consigne du sujet).
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score
from sklearn.preprocessing import QuantileTransformer

GRAINE = 42
EXCLUES = ["code_cr", "dept", "rdv"]
NUMERIQUES = ["effectif", "ca_total_FL", "age", "endettement", "ratio_benef", "evo_benefice", "evo_effectif",
              "evo_risque", "risque_rang"]
NOMINALES = ["type_com", "activite", "actionnaire", "forme_jur_simpl", "exporte"]
ORDRE_RISQUE = ["1-6", "7", "8-10", "11-13", "14"]   # 7 = risque élevé, 14 = risque faible
SEUIL_ASYMETRIE = 10   # |asymétrie| au-delà de laquelle une numérique passe par les rangs (seuil arbitraire, voir le notebook)


def variables_derivees(df):
    """Ajoute risque_rang (rang de la classe) et exporte (export > 1 ; valeurs 0 et 1 = non).

    Colonnes utilisées seulement par les tests de robustesse : risque_classe (classe en texte, sans ordre),
    chgt_dir_3 (non / oui / Non renseigné) et exporte_connu (« inconnu » quand l'export a été tiré au sort).
    """
    d = df.copy()
    d["risque_rang"] = d["risque"].astype(str).map({m: i for i, m in enumerate(ORDRE_RISQUE)}).astype(float)
    d["exporte"] = np.where(d["ca_export_FK"] > 1, "oui", "non")
    d["risque_classe"] = d["risque"].astype(str)
    d["chgt_dir_3"] = d["chgt_dir"].map({0: "non", 1: "oui"}).fillna("Non renseigné")
    d["exporte_connu"] = np.where(d["ca_export_FK_manquant"] == 1, "inconnu", d["exporte"])
    return d


def regrouper_rares(serie, seuil_rare=0.01):
    """Regroupe en « Autres (rares) » les modalités qui pèsent moins de `seuil_rare` de la base."""
    parts = serie.value_counts(normalize=True)
    return serie.where(~serie.isin(parts[parts < seuil_rare].index), "Autres (rares)")


def variables_a_rang(d, numeriques=None, seuil=SEUIL_ASYMETRIE):
    """Numériques très asymétriques (quelques valeurs extrêmes), donc à transformer par les rangs."""
    numeriques = NUMERIQUES if numeriques is None else numeriques
    return [v for v in numeriques if abs(d[v].astype(float).skew()) > seuil]


def preparer(d, seuil_rare=0.01, numeriques=None, nominales=None, poids="variable", rangs="auto"):
    """Matrice numérique du clustering.

    poids="variable" (référence) : chaque variable d'origine a le même poids (variance totale = 1).
    poids="colonne" : chaque indicatrice est réduite comme une variable numérique, donc une variable
    nominale pèse d'autant plus qu'elle a de modalités (pondération habituelle « one-hot + standardisation »).
    Numériques : centrage-réduction ; pour les variables très asymétriques, une transformation par rangs vers
    une loi normale la précède (insensible aux valeurs extrêmes). rangs="auto" (référence) : rangs seulement pour
    les variables dont |asymétrie| > SEUIL_ASYMETRIE ; rangs=True : rangs pour toutes ; rangs=False : pour aucune ;
    une liste de noms est aussi acceptée. Nominales : modalités de moins de 1 % regroupées.
    """
    numeriques = NUMERIQUES if numeriques is None else numeriques
    nominales = NOMINALES if nominales is None else nominales
    num = d[numeriques].astype(float).to_numpy()
    if isinstance(rangs, str) and rangs == "auto":
        a_rang = variables_a_rang(d, numeriques)
    elif isinstance(rangs, bool):
        a_rang = list(numeriques) if rangs else []
    else:
        a_rang = list(rangs)
    if a_rang:
        idx = [numeriques.index(v) for v in a_rang]
        q = QuantileTransformer(n_quantiles=1000, output_distribution="normal", subsample=None, random_state=GRAINE)
        num[:, idx] = q.fit_transform(num[:, idx])
    num = (num - num.mean(axis=0)) / num.std(axis=0)
    blocs = [pd.DataFrame(num, columns=numeriques, index=d.index)]
    for v in nominales:
        s = regrouper_rares(d[v], seuil_rare)
        ind = pd.get_dummies(s, prefix=v).astype(float)
        ind = ind - ind.mean()
        if poids == "variable":
            blocs.append(ind / np.sqrt(ind.var(ddof=0).sum()))
        else:
            blocs.append(ind / ind.std(ddof=0))
    return pd.concat(blocs, axis=1)


def reduire(X, part_variance=0.80):
    """ACP : on garde le nombre de composantes qui conserve la part de variance demandée."""
    acp = PCA(random_state=GRAINE).fit(X)
    n = int(np.searchsorted(np.cumsum(acp.explained_variance_ratio_), part_variance) + 1)
    return acp.transform(X)[:, :n], acp, n


def kmeans(Z, k, graine=GRAINE, n_init=10):
    return KMeans(n_clusters=k, n_init=n_init, random_state=graine).fit_predict(Z)


def criteres_k(Z, valeurs_k=range(2, 9), taille=10000):
    """Pour chaque k : inertie intra, silhouette et Davies-Bouldin (échantillon), stabilité entre sous-échantillons."""
    rng = np.random.default_rng(GRAINE)
    ech = rng.choice(len(Z), size=min(taille, len(Z)), replace=False)
    lignes = []
    for k in valeurs_k:
        modele = KMeans(n_clusters=k, n_init=10, random_state=GRAINE).fit(Z)
        # stabilité : modèles appris sur 5 sous-échantillons de 50 %, comparés au modèle complet (ARI, 1 = identique)
        ari = []
        for essai in range(5):
            sous = rng.choice(len(Z), size=len(Z) // 2, replace=False)
            m = KMeans(n_clusters=k, n_init=10, random_state=essai).fit(Z[sous])
            ari.append(adjusted_rand_score(modele.labels_, m.predict(Z)))
        lignes.append({"k": k, "inertie": modele.inertia_,
                       "silhouette": silhouette_score(Z[ech], modele.labels_[ech]),
                       "davies_bouldin": davies_bouldin_score(Z[ech], modele.labels_[ech]),
                       "stabilite_ARI": np.mean(ari), "plus_petit_groupe_%": 100 * np.bincount(modele.labels_).min() / len(Z)})
    return pd.DataFrame(lignes).set_index("k")


def cah_ward(Z, k, taille=10000, graine=GRAINE):
    """CAH (critère de Ward) sur un échantillon, puis affectation de chaque entreprise au centre le plus proche.

    La CAH sur 108 521 lignes demanderait des dizaines de Go de mémoire. Renvoie (groupes, arbre, indices).
    """
    rng = np.random.default_rng(graine)
    ech = rng.choice(len(Z), size=min(taille, len(Z)), replace=False)
    arbre = linkage(Z[ech], method="ward")
    g = fcluster(arbre, k, criterion="maxclust") - 1
    centres = np.vstack([Z[ech][g == i].mean(axis=0) for i in range(k)])
    distances = ((Z ** 2).sum(axis=1)[:, None] - 2 * Z @ centres.T + (centres ** 2).sum(axis=1)[None, :])
    return distances.argmin(axis=1), arbre, ech


def numeroter(groupes, reference=None):
    """Renumérote les groupes : par taille décroissante, ou pour correspondre au mieux à une partition de référence."""
    groupes = pd.Series(groupes)
    if reference is None:
        ordre = groupes.value_counts().index
        return groupes.map({g: i + 1 for i, g in enumerate(ordre)}).to_numpy()
    from scipy.optimize import linear_sum_assignment
    t = pd.crosstab(groupes, pd.Series(reference))
    lignes, colonnes = linear_sum_assignment(-t.to_numpy())
    return groupes.map({t.index[i]: t.columns[j] for i, j in zip(lignes, colonnes)}).to_numpy()


def profil_numerique(d, groupes):
    """Médianes des variables numériques d'origine par groupe, avec la colonne « Ensemble »."""
    cols = ["effectif", "ca_total_FL", "age", "endettement", "ratio_benef", "evo_benefice", "evo_effectif"]
    t = d[cols].groupby(groupes).median().T
    t["Ensemble"] = d[cols].median()
    return t


def profil_moyennes(d, groupes):
    """Moyennes utiles quand la médiane vaut 0 partout (évolutions) et parts en %."""
    t = pd.DataFrame({
        "evo_risque moyenne": d["evo_risque"].groupby(groupes).mean(),
        "% effectif en hausse": 100 * (d["evo_effectif"] > 0).groupby(groupes).mean(),
        "% bénéfice en hausse": 100 * (d["evo_benefice"] > 0).groupby(groupes).mean(),
        "% exportatrices": 100 * (d["exporte"] == "oui").groupby(groupes).mean(),
    }).T
    t["Ensemble"] = [d["evo_risque"].mean(), 100 * (d["evo_effectif"] > 0).mean(),
                     100 * (d["evo_benefice"] > 0).mean(), 100 * (d["exporte"] == "oui").mean()]
    return t


def profil_categoriel(d, groupes, variable):
    """Pourcentages de chaque modalité dans chaque groupe (colonnes = 100 %), avec « Ensemble »."""
    t = 100 * pd.crosstab(d[variable], groupes, normalize="columns")
    t["Ensemble"] = 100 * d[variable].value_counts(normalize=True)
    return t


# ---------- Comparaison des méthodes et robustesse ----------

def caracteriser(d, groupes):
    """Fiche courte d'une partition : une colonne par groupe, les indicateurs qui distinguent les profils.

    Médianes pour les montants, pourcentages pour le reste ; `rdv` n'est qu'une ligne de lecture, il n'a pas servi.
    """
    g = pd.Series(np.asarray(groupes), index=d.index)
    part = lambda masque: 100 * masque.groupby(g).mean()
    lignes = {
        "part des entreprises %": 100 * g.value_counts(normalize=True),
        "effectif médian": d["effectif"].groupby(g).median(),
        "CA total médian": d["ca_total_FL"].groupby(g).median(),
        "âge médian": d["age"].groupby(g).median(),
        "ratio_benef médian": d["ratio_benef"].groupby(g).median(),
        "% bénéfice en hausse": part(d["evo_benefice"] > 0),
        "% risque 14 (faible)": part(d["risque"].astype(str) == "14"),
        "% risque 8-10 ou 11-13": part(d["risque"].astype(str).isin(["8-10", "11-13"])),
        "% SARL": part(d["forme_jur_simpl"] == "SARL"),
        "% SAS": part(d["forme_jur_simpl"] == "Société par actions simplifiée"),
        "% affaire personnelle": part(d["forme_jur_simpl"] == "Affaire personnelle"),
        "% sans actionnaire": part(d["actionnaire"] == "pas d'actionnaire"),
        "% détenue par une entreprise": part(d["actionnaire"] == "entreprise"),
        "% exportatrices": part(d["exporte"] == "oui"),
        "% export tiré au sort": part(d["ca_export_FK_manquant"] == 1),
        "taux de rdv %": part(d["rdv"] == 1),
    }
    return pd.DataFrame(lignes).T


def cote_a_cote(d, partitions):
    """Fiches de plusieurs partitions côte à côte : colonnes (profil, méthode). partitions = {nom: groupes}."""
    fiches = {nom: caracteriser(d, g) for nom, g in partitions.items()}
    t = pd.concat(fiches, axis=1).swaplevel(axis=1)
    t = t[sorted(t.columns, key=lambda c: (c[0], list(partitions).index(c[1])))]
    t.columns = pd.MultiIndex.from_tuples([(f"Profil {p}", m) for p, m in t.columns])
    return t


def accord(reference, groupes):
    """Accord entre deux partitions : ARI (1 = identiques, 0 = pas mieux que le hasard) et % de même profil,
    après renumérotation des groupes pour correspondre au mieux à la référence."""
    g = numeroter(groupes, reference)
    return {"ARI": adjusted_rand_score(reference, g), "% même profil": 100 * np.mean(g == reference)}, g


def partition_variante(d, k=3, acp=True, **options):
    """K-means sur une préparation modifiée (options transmises à `preparer`)."""
    X = preparer(d, **options)
    Z = reduire(X, 0.80)[0] if acp else X.to_numpy()
    return kmeans(Z, k)


def robustesse(d, reference, variantes, k=3):
    """Pour chaque variante {nom: options}, K-means puis accord avec la référence, taille et taux de rdv par profil.

    Renvoie (tableau de synthèse, {nom: groupes renumérotés}).
    """
    lignes, groupes = [], {}
    for nom, options in variantes.items():
        mesure, g = accord(reference, partition_variante(d, k=k, **options))
        groupes[nom] = g
        ligne = {"variante": nom, **mesure}
        for p in range(1, k + 1):
            ligne[f"part profil {p} %"] = 100 * np.mean(g == p)
        for p in range(1, k + 1):
            ligne[f"rdv profil {p} %"] = 100 * d["rdv"].to_numpy()[g == p].mean()
        lignes.append(ligne)
    return pd.DataFrame(lignes).set_index("variante"), groupes
