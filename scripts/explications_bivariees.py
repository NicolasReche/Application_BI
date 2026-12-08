# Explications des tableaux et graphiques des rapports bivariés : pour chaque bloc, « But » (à quoi il sert et
# comment le lire), « On observe » (chiffres calculés sur la paire) et « On en tire » (conclusion prudente).
# Les chiffres viennent des mêmes données et des mêmes fonctions que les notebooks ; les phrases sont des
# gabarits à règles, à relire. Utilisé par generer_rapports_bivaries.py.
# Aide : script produit avec Claude Code (IA), 07/12/2026
import contextlib
import functools
import html
import io

from scipy import stats

import outils_bivarie as ob

PETIT = 200  # sous cet effectif, un groupe est jugé trop petit pour comparer des pourcentages

# Graphiques produits par les notebooks, dans l'ordre, pour chaque type de paire
GRAPHIQUES = {
    "nominale × nominale": ["carte_pct", "carte_residus"],
    "nominale × ordinale": ["carte_pct", "carte_residus"],
    "binaire × nominale": ["barres_taux", "carte_residus"],
    "binaire × ordinale": ["carte_pct", "barres_taux"],
    "ordinale × ordinale": ["carte_pct", "carte_residus"],
    "binaire × binaire": ["carte_pct", "barres_taux"],
}


@functools.lru_cache(maxsize=1)
def donnees():
    return ob.charger_donnees_nettoyees()


def _muet(fonction, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return fonction(*args, **kwargs)


def nb(v, d=0):
    """Nombre à la française : espace pour les milliers, virgule décimale."""
    return f"{v:,.{d}f}".replace(",", " ").replace(".", ",")


def p_txt(p):
    return "≈ 0" if p < 1e-10 else (f"= {p:.2g}".replace(".", ","))


def m(v):
    return f"« {html.escape(str(v))} »"


ECHELLE_RISQUE = " <i>Rappel : pour <code>risque</code>, 7 = risque élevé et 14 = risque faible : un chiffre ou un rang plus grand signifie moins de risque. Pour <code>evo_risque</code>, positif = amélioration (déduit des données).</i>"


def boite(but=None, observe=None, tire=None):
    """HTML des encadrés placés avant (but) et après (observation, conclusion) un tableau ou un graphique."""
    avant = f"<div class='but'><b>But.</b> {but}</div>" if but else ""
    apres = ""
    if observe or tire:
        apres = "<div class='obs'>"
        apres += f"<p><b>On observe.</b> {observe}</p>" if observe else ""
        apres += f"<p><b>On en tire.</b> {tire}</p>" if tire else ""
        apres += "</div>"
    return avant, apres


class Paire:
    """Toutes les mesures d'une paire, orientée comme dans le notebook."""

    def __init__(self, a, b):
        df = donnees()
        self.x, self.y = ob._orienter(df[a], df[b])
        self.type = ob.type_paire(a, b)
        self.X, self.Y = f"<code>{self.x.name}</code>", f"<code>{self.y.name}</code>"
        self.t = ob.croiser(self.x, self.y, "exclure", ob.ORDRES.get(self.x.name), ob.ORDRES.get(self.y.name))
        self.stats = ob._statistiques(self.t)
        self.n = self.stats["n"]
        self.lignes = self.t.sum(axis=1)
        self.profil = 100 * self.t.div(self.lignes, axis=0)
        self.global_ = 100 * self.t.sum(axis=0) / self.n
        self.attendus = ob.effectifs_theoriques(self.t)
        self.residus = ob.residus_standardises(self.x, self.y, "exclure", ob.ORDRES.get(self.x.name),
                                               ob.ORDRES.get(self.y.name))

    # ---------- faits réutilisés ----------
    def force(self):
        return (f"V = {nb(self.stats['V'], 3)} : à comparer aux autres paires (0 = aucun lien, 1 = une variable "
                "détermine l'autre).")

    def ecart_profil(self):
        """Case dont le pourcentage en ligne s'éloigne le plus du pourcentage global (lignes assez grandes)."""
        grandes = self.lignes[self.lignes >= PETIT].index
        if len(grandes) == 0:
            grandes = self.lignes.index
        ecart = self.profil.loc[grandes] - self.global_
        i, j = ecart.abs().stack().idxmax()
        return i, j, self.profil.loc[i, j], self.global_[j]

    def cases_residus(self):
        r = self.residus.stack()
        obs = self.t.stack().reindex(r.index)
        r = r[obs >= 30]
        return r.idxmax(), r.max(), r.idxmin(), r.min(), int((r.abs() > 3).sum()), len(self.residus.stack())

    def taux(self):
        return _muet(ob.taux_par_modalite, self.x, self.y, ordre=ob.ORDRES.get(self.x.name))

    def phrase_case(self, case):
        i, j = case
        return (f"{self.X} = {m(i)} avec {self.Y} = {m(j)} ({nb(self.t.loc[i, j])} lignes contre "
                f"{nb(self.attendus.loc[i, j])} attendues)")

    # ---------- blocs de texte ----------
    def bloc(self, genre):
        avant, apres = getattr(self, "bloc_" + genre)()
        if genre in ("rangs", "tendance", "correlations") and "risque" in (self.x.name, self.y.name):
            apres = apres[:-len("</div>")] + f"<p>{ECHELLE_RISQUE}</p></div>"
        return avant, apres

    def bloc_contingence(self):
        i, j = self.t.stack().idxmax()
        rares = int((self.t.values < 5).sum())
        but = (f"<b>Table de contingence</b> : compter les entreprises pour chaque combinaison de {self.X} (lignes) et "
               f"{self.Y} (colonnes). C'est la matière première de tous les calculs ; « Total » donne les marges.")
        observe = (f"{nb(self.n)} entreprises, table {self.t.shape[0]} × {self.t.shape[1]}. La case la plus peuplée est "
                   f"{m(i)} × {m(j)} ({nb(self.t.loc[i, j])}, soit {nb(100 * self.t.loc[i, j] / self.n, 1)} %). "
                   f"{rares} case(s) sur {self.t.size} contiennent moins de 5 entreprises.")
        tire = ("Des effectifs bruts ne montrent pas un lien : une grosse case peut venir de grosses marges. "
                "Il faut passer aux pourcentages."
                + (" Les cases presque vides invitent à regrouper des modalités." if rares else ""))
        return boite(but, observe, tire)

    def bloc_profil(self):
        i, j, p, g = self.ecart_profil()
        but = (f"<b>Pourcentages par ligne</b> (profils) : dans chaque modalité de {self.X}, la répartition de {self.Y}. "
               "Chaque ligne fait 100 %. Si les variables étaient indépendantes, toutes les lignes se ressembleraient.")
        observe = (f"L'écart le plus marqué (parmi les modalités d'au moins {PETIT} lignes) : pour {self.X} = {m(i)}, "
                   f"{self.Y} = {m(j)} pèse {nb(p, 1)} % contre {nb(g, 1)} % en moyenne ({nb(p - g, 1)} points).")
        tire = "Plus les lignes diffèrent, plus le lien est fort ; la mesure globale de cette différence est le V de Cramér."
        return boite(but, observe, tire)

    def bloc_chi2(self):
        s = self.stats
        but = ("<b>Test du χ² d'indépendance et V de Cramér</b> : le χ² répond à « y a-t-il un lien ? » (H0 : aucun), "
               "V répond à « est-il important ? » (0 = aucun, 1 = total).")
        observe = (f"χ² = {nb(s['chi2'], 1)}, p {p_txt(s['p'])}, V = {nb(s['V'], 3)}. Conditions de validité "
                   + ("respectées." if s["conditions_ok"] else "<b>non respectées</b> (trop d'effectifs attendus très petits)."))
        if 0.05 / 45 <= s["p"] < 0.05:
            tire = ("H0 est rejetée au seuil de 5 %, mais <b>pas après la correction de Bonferroni</b> sur les 45 paires "
                    "(seuil 0,0011) : le lien n'est pas établi. " + self.force())
        elif s["p"] < 0.05:
            tire = "H0 est rejetée : le lien existe statistiquement. " + self.force()
        else:
            tire = "H0 n'est pas rejetée : aucun lien détecté, malgré le grand nombre de lignes."
        if not s["conditions_ok"]:
            tire += " La p-valeur est à prendre avec prudence : se fier à V et aux écarts, puis regrouper les modalités rares."
        return boite(but, observe, tire)

    def bloc_kruskal(self):
        r = _muet(ob.test_kruskal, self.x, self.y, afficher=False)
        e = r["epsilon2"]
        but = (f"<b>Test de Kruskal-Wallis</b> : il utilise l'ordre de {self.Y} (remplacé par des rangs) et demande si le "
               f"niveau est le même dans toutes les modalités de {self.X}. ε² mesure la force (0 à 1).")
        observe = f"H = {nb(r['H'], 1)}, p {p_txt(r['p'])}, ε² = {nb(e, 4)}."
        tire = (("Le niveau diffère selon les groupes" if r["p"] < 0.05 else "Aucune différence de niveau détectée")
                + ", mais l'ampleur est donnée par ε² (0 = aucune différence, 1 = différence totale).")
        return boite(but, observe, tire)

    def bloc_rangs(self):
        r = _muet(ob.test_kruskal, self.x, self.y, afficher=False)["resume"]
        grands = r[r.iloc[:, 0] >= PETIT]
        grands = grands if len(grands) else r
        moyenne = grands.columns[-1]
        haut, bas = grands[moyenne].idxmax(), grands[moyenne].idxmin()
        but = (f"<b>Rang moyen par modalité</b> : 1 = premier niveau de {self.Y}. Plus le rang moyen est grand, plus le "
               f"groupe de {self.X} se situe haut sur l'échelle.")
        observe = (f"Parmi les groupes d'au moins {PETIT} lignes, le plus haut est {m(haut)} "
                   f"({nb(grands.loc[haut, moyenne], 2)}) et le plus bas {m(bas)} ({nb(grands.loc[bas, moyenne], 2)}).")
        tire = (f"L'écart entre extrêmes est de {nb(grands.loc[haut, moyenne] - grands.loc[bas, moyenne], 2)} rang(s) : "
                "c'est lui qui dit si la différence compte en pratique.")
        return boite(but, observe, tire)

    def bloc_taux(self):
        g = self.taux()
        global_ = float(100 * (self.y.reindex(self.x.dropna().index).dropna().astype(float).mean()))
        grands = g[g["effectif"] >= PETIT]
        grands = grands if len(grands) else g
        haut, bas = grands["taux_%"].idxmax(), grands["taux_%"].idxmin()
        dessus = grands[grands["IC95_bas_%"] > global_]
        dessous = grands[grands["IC95_haut_%"] < global_]
        petits = g[g["effectif"] < PETIT]
        but = (f"<b>Taux par modalité</b> : part des entreprises avec {self.Y} = 1 dans chaque groupe de {self.X}, avec "
               "son intervalle de confiance à 95 % (IC). Un IC entièrement au-dessus ou au-dessous du taux global "
               "signale un écart fiable.")
        observe = (f"Taux global {nb(global_, 2)} %. Parmi les groupes d'au moins {PETIT} lignes : maximum {m(haut)} "
                   f"{nb(grands.loc[haut, 'taux_%'], 2)} % ({nb(grands.loc[haut, 'effectif'])} lignes), minimum {m(bas)} "
                   f"{nb(grands.loc[bas, 'taux_%'], 2)} % ({nb(grands.loc[bas, 'effectif'])} lignes). "
                   f"{len(dessus)} groupe(s) nettement au-dessus du global, {len(dessous)} nettement au-dessous.")
        tire = (f"Les groupes dont l'IC dépasse le taux global sont les candidats à étudier pour {self.Y}."
                if len(dessus) else "Aucun grand groupe ne dépasse clairement le taux global.")
        if len(petits):
            tire += f" {len(petits)} groupe(s) de moins de {PETIT} lignes : leurs taux ne sont pas fiables."
        return boite(but, observe, tire)

    def bloc_tendance(self):
        r = _muet(ob.test_tendance, self.x, self.y, afficher=False)
        serie = self.taux().loc[list(self.t.index), "taux_%"]
        monotone = serie.is_monotonic_increasing or serie.is_monotonic_decreasing
        but = (f"<b>Test de tendance de Cochran-Armitage</b> : le taux de {self.Y} = 1 monte-t-il ou descend-il "
               f"régulièrement quand {self.X} monte ?")
        observe = (f"Z = {nb(r['Z'], 2)}, p {p_txt(r['p'])} : tendance globale "
                   + ("à la hausse" if r["Z"] > 0 else "à la baisse") + ". La suite des taux est "
                   + ("régulière (monotone)." if monotone else "<b>irrégulière</b> (non monotone)."))
        if r["p"] >= 0.05:
            tire = "Pas de tendance détectée."
        elif monotone:
            tire = "La tendance résume bien la relation ; sa taille se lit dans τ-b et dans les taux."
        else:
            tire = "Une tendance unique résume mal la relation : lire les taux niveau par niveau et garder la variable en classes."
        return boite(but, observe, tire)

    def bloc_correlations(self):
        if self.y.name in ob.ORDRES:
            c = _muet(ob._correlations_rangs, self.x, self.y)
        else:  # ordinale × binaire : rang de l'ordinale contre 0/1, comme dans le notebook
            d = donnees()[[self.x.name, self.y.name]].dropna()
            rangs, cible = ob._rangs(d[self.x.name]), d[self.y.name].astype(int)
            c = {"spearman": stats.spearmanr(rangs, cible).statistic, "kendall_tau_b": stats.kendalltau(rangs, cible).statistic}
        rho, tau = c["spearman"], c["kendall_tau_b"]
        but = ("<b>Mesures d'association ordonnée</b> (ρ de Spearman, τ-b de Kendall, γ) : quand une variable monte, "
               "l'autre monte-t-elle aussi ? De −1 (ordres opposés) à +1 (même ordre).")
        observe = f"ρ = {nb(rho, 3)}, τ-b = {nb(tau, 3)}" + (f", γ = {nb(c['gamma'], 3)}" if "gamma" in c else "") + "."
        tire = ("Lien " + ("positif : les deux variables montent ensemble." if tau > 0
                                      else "négatif : quand l'une monte, l'autre descend.")
                + " C'est un lien d'ordre, pas une cause.")
        return boite(but, observe, tire)

    def bloc_rapports(self):
        r = _muet(ob.risque_relatif, self.x, self.y, afficher=False)
        o = _muet(ob.test_2x2, self.x, self.y, afficher=False)
        but = (f"<b>Rapport de taux, rapport de cotes et test de Fisher</b> : de combien {self.Y} = 1 change quand "
               f"{self.X} passe de 0 à 1. La valeur 1 signifie « aucun lien » ; l'IC dit la précision.")
        observe = (f"Taux {nb(100 * r['taux_ligne0'], 2)} % contre {nb(100 * r['taux_ligne1'], 2)} % ; rapport de taux "
                   f"{nb(r['rapport_taux'], 3)} (IC {nb(r['ic95'][0], 3)} à {nb(r['ic95'][1], 3)}), rapport de cotes "
                   f"{nb(o['odds_ratio'], 3)}, Fisher p {p_txt(o['p_fisher'])}.")
        tire = (f"L'écart est de {nb(100 * abs(r['difference']), 2)} point(s). "
                + ("L'IC contient 1 : pas de lien démontré." if r["ic95"][0] <= 1 <= r["ic95"][1]
                   else "L'IC n'inclut pas 1, mais juger la taille de l'écart avant la significativité."))
        return boite(but, observe, tire)

    # ---------- graphiques ----------
    def graphique(self, genre):
        if genre == "carte_pct":
            i, j = self.profil.stack().idxmax()
            _, jj, p, g = self.ecart_profil()
            but = ("<b>Carte de chaleur des pourcentages par ligne</b> : la même information que le tableau des profils, "
                   "en couleurs. Plus une case est foncée, plus sa part dans la ligne est grande. Lire ligne par ligne.")
            observe = (f"Case la plus foncée : {m(i)} × {m(j)} ({nb(self.profil.loc[i, j], 1)} %). "
                       f"Colonne {m(jj)} : {nb(self.profil[jj].min(), 1)} % à {nb(self.profil[jj].max(), 1)} % selon les lignes.")
            tire = ("Des colonnes de couleur uniforme signifient « pas de lien » ; des couleurs qui changent d'une ligne à "
                    "l'autre signalent un lien. Une colonne foncée partout reflète seulement une modalité fréquente.")
            return boite(but, observe, tire)
        if genre == "carte_residus":
            haut, vh, bas, vb, forts, total = self.cases_residus()
            but = ("<b>Carte des résidus standardisés</b> : elle montre <i>où</i> se situe le lien. Une couleur indique "
                   "plus de cas que sous indépendance (résidu positif), l'autre moins (négatif) ; près de 0 : rien à signaler.")
            observe = (f"Plus fort excès : {self.phrase_case(haut)}, résidu {nb(vh, 1)}. Plus fort déficit : "
                       f"{self.phrase_case(bas)}, résidu {nb(vb, 1)}. {forts} case(s) sur {total} (avec au moins 30 lignes) "
                       "dépassent 3 en valeur absolue.")
            tire = ("Ces cases expliquent l'essentiel du χ². Avec autant de lignes, un grand résidu peut correspondre à un "
                    "écart modeste en pourcentage : comparer observé et attendu.")
            return boite(but, observe, tire)
        if genre == "barres_taux":
            g = self.taux()
            grands = g[g["effectif"] >= PETIT]
            grands = grands if len(grands) else g
            haut, bas = grands["taux_%"].idxmax(), grands["taux_%"].idxmin()
            but = (f"<b>Barres des taux de {self.Y} = 1</b> : une barre par modalité de {self.X} ; le trait gris est l'IC à "
                   "95 %, la ligne rouge en pointillés le taux global. Une barre dont le trait ne touche pas la ligne "
                   "rouge s'écarte de façon fiable.")
            observe = (f"Barre la plus haute (au moins {PETIT} lignes) : {m(haut)} ({nb(grands.loc[haut, 'taux_%'], 2)} %) ; "
                       f"la plus basse : {m(bas)} ({nb(grands.loc[bas, 'taux_%'], 2)} %). Écart : "
                       f"{nb(grands.loc[haut, 'taux_%'] - grands.loc[bas, 'taux_%'], 2)} points.")
            tire = "De longs traits gris signalent des groupes trop petits pour conclure. " + self.force()
            return boite(but, observe, tire)
        raise ValueError(genre)


# Colonnes des tableaux de synthèse
COLONNES = {"V": "force de l'association (0 à 1)", "p_chi2": "p-valeur du χ²",
            "conditions_chi2": "False = χ² peu fiable", "epsilon2": "force sur les rangs (Kruskal-Wallis)",
            "p_kruskal": "p-valeur de Kruskal-Wallis", "taux_min_%": "plus petit taux observé",
            "taux_max_%": "plus grand taux observé", "Z_tendance": "sens et netteté de la tendance",
            "p_tendance": "p-valeur de la tendance", "tau_b": "association ordonnée (−1 à +1)",
            "spearman": "corrélation des rangs", "gamma": "association ordonnée sans les ex æquo",
            "rapport_taux": "1 = aucun lien", "rapport_cotes": "1 = aucun lien", "p_fisher": "p-valeur exacte", "n": "lignes utilisées"}


def synthese(type_):
    s = _muet(ob.synthese_type, donnees(), type_)
    colonnes = " ; ".join(f"<code>{c}</code> : {COLONNES[c]}" for c in s.columns if c in COLONNES)
    but = ("<b>Tableau de synthèse</b> : une ligne par paire, classée de la plus forte à la plus faible, pour repérer "
           f"d'un coup d'œil les paires à regarder. Colonnes : {colonnes}.")
    premiere = s.iloc[0]
    faux = int((~s["conditions_chi2"].astype(bool)).sum())
    observe = (f"{len(s)} paire(s). La plus forte est <code>{premiere['x']}</code> × "
               f"<code>{premiere['y']}</code> (V = {nb(premiere['V'], 3)}). Conditions du χ² non respectées : {faux} paire(s).")
    tire = (f"Lire en priorité les paires en tête de tableau ; V va de {nb(s['V'].max(), 3)} à {nb(s['V'].min(), 3)} "
            "dans ce type.")
    return boite(but, observe, tire)


def vue_ensemble(numero):
    """Explications des sorties du notebook 00, dans leur ordre d'apparition (hors dimensions du fichier)."""
    r = ob.resume_variables(donnees())
    manquants = r[r["manquants"] > 0]
    desequilibre = r["part du mode_%"].idxmax()
    textes = [
        ("<b>Liste par nature</b> : la nature (nominale, ordinale, binaire) décide des mesures autorisées.",
         "6 nominales, 2 ordinales, 2 binaires.", "Les 6 types de paires des rapports 01 à 06 découlent de ce classement."),
        ("<b>Résumé par variable</b> : modalités, manquants, modalité la plus fréquente (mode) et la plus rare.",
         f"Manquants restants : {', '.join(manquants.index)}. Mode le plus dominant : <code>{desequilibre}</code> "
         f"({nb(r.loc[desequilibre, 'part du mode_%'], 1)} %).",
         "Les modalités très rares et les classes déséquilibrées sont à surveiller avant tout test."),
        (None, None, None),  # simple phrase « variables non détaillées » : pas d'encadré
        ("<b>Effectifs de chaque modalité</b> : voir quelles modalités sont assez peuplées.",
         "Certaines modalités de <code>forme_jur_simpl</code> et <code>evo_risque</code> comptent moins de 200 lignes.",
         "Les regrouper rendrait les tests plus fiables (proposition non appliquée)."),
        ("<b>Départements</b> : <code>dept</code> a trop de modalités pour être détaillé ici.",
         "88 départements.", "Un regroupement (caisse ou région) est à envisager."),
        ("<b>Nombre de paires par type</b>.", "45 paires au total.",
         "Chaque type a son rapport et sa méthode."),
        ("<b>Paires avec <code>rdv</code></b>, la variable que le projet veut expliquer.", "9 paires.",
         "Ce sont les paires prioritaires pour la prospection."),
    ]
    return boite(*textes[numero]) if numero < len(textes) else ("", "")
