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


def variables_derivees(df):
    """Ajoute risque_rang (rang de la classe) et exporte (export > 1 ; valeurs 0 et 1 = non)."""
    d = df.copy()
    d["risque_rang"] = d["risque"].astype(str).map({m: i for i, m in enumerate(ORDRE_RISQUE)}).astype(float)
    d["exporte"] = np.where(d["ca_export_FK"] > 1, "oui", "non")
    return d


def preparer(d, seuil_rare=0.01):
    """Matrice numérique du clustering. Chaque variable d'origine y a le même poids (variance totale = 1).

    Numériques : transformation par rangs vers une loi normale (insensible aux valeurs extrêmes).
    Nominales : modalités de moins de 1 % regroupées, indicatrices centrées, bloc ramené à une variance de 1.
    """
    q = QuantileTransformer(n_quantiles=1000, output_distribution="normal", subsample=None, random_state=GRAINE)
    num = q.fit_transform(d[NUMERIQUES].astype(float))
    num = (num - num.mean(axis=0)) / num.std(axis=0)
    blocs = [pd.DataFrame(num, columns=NUMERIQUES, index=d.index)]
    for v in NOMINALES:
        parts = d[v].value_counts(normalize=True)
        s = d[v].where(~d[v].isin(parts[parts < seuil_rare].index), "Autres (rares)")
        ind = pd.get_dummies(s, prefix=v).astype(float)
        ind = ind - ind.mean()
        blocs.append(ind / np.sqrt(ind.var(ddof=0).sum()))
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


def cah_ward(Z, k, taille=10000):
    """CAH (critère de Ward) sur un échantillon, puis affectation de chaque entreprise au centre le plus proche.

    La CAH sur 108 576 lignes demanderait des dizaines de Go de mémoire. Renvoie (groupes, arbre, indices).
    """
    rng = np.random.default_rng(GRAINE)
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
