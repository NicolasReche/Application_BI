# Consigne — Analyse des variables

## 📌 Le sujet et les données

### Le sujet
Une compagnie d'assurances veut **augmenter son nombre de clients**. Elle a sélectionné environ 108 000 entreprises prospects, notamment selon leur situation financière. Ses caisses régionales les ont contactées pour obtenir un **premier rendez-vous téléphonique** avec un commercial.

Le projet consiste à :
1. **présenter les résultats** de la campagne : qui a accepté un rendez-vous ?
2. **identifier des profils** d'entreprises similaires ;
3. **décrire leur comportement** face à la prise de rendez-vous, pour mieux cibler les prochaines campagnes.

### Les données
Un fichier CSV, [`base_prospect.csv`](../DATA/base_prospect.csv) : **108 576 lignes** (une par entreprise) et **18 variables**.

| Thème | Variables |
|---|---|
| **Localisation** | `code_cr` (caisse régionale), `dept` (département), `type_com` (type de commune) |
| **Profil de l'entreprise** | `effectif` (nombre d'employés), `age`, `activite` (secteur), `actionnaire` (actionnariat), `forme_jur_simpl` (forme juridique), `chgt_dir` (changement de direction récent) |
| **Finances** | `ca_total_FL` (chiffre d'affaires), `ca_export_FK` (exportation), `risque` (santé financière), `endettement` (ratio d'endettement), `ratio_benef` (ratio sur bénéfice) |
| **Évolutions** | `evo_benefice` (bénéfice), `evo_effectif` (effectif), `evo_risque` (risque) |
| **Résultat de la campagne** | `rdv` : rendez-vous accepté (1) ou non (0) |

**À savoir**
- Toutes les variables viennent d'une enquête préalable, **sauf `rdv`**, obtenue lors de la prise de contact.
- Pour `risque`, **7 = risque élevé** et **14 = risque faible**.
- Environ **10 %** des entreprises du fichier ont accepté un rendez-vous.

---

## 🎯 But
**Analyser les données**, puis **les nettoyer**. L'analyse sert à comprendre les variables et à repérer les problèmes que le nettoyage devra traiter.

**Démarche :** 1. Nature et codage → 2. Analyse univariée → 3. Analyse bivariée → 4. Nettoyage

---

## 1. Nature et codage
Pour **chaque variable**, identifier sa **nature** (quantitative ou catégorielle) et son **codage**.

---

## 2. Analyse descriptive univariée
Réaliser une analyse descriptive et univariée de chaque variable. **Les statistiques et les graphiques dépendent de la nature de la variable.**

| Nature | Statistiques et description |
|---|---|
| **Quantitative** | Moyenne, écart-type, médiane, quartiles |
| **Catégorielle (qualitative)** | Mode, table de contingence |

### Les types de variables

| Famille | Type | Définition | Exemples du projet |
|---|---|---|---|
| **Catégorielle** | **Nominale** | Modalités sans ordre | `code_cr`, `dept`, `type_com`, `activite`, `actionnaire`, `forme_jur_simpl` |
| **Catégorielle** | **Ordinale** | Modalités ordonnées, écarts non nécessairement égaux | `risque`, `evo_risque` (choix de méthode) |
| **Catégorielle** | **Binaire** | Deux modalités seulement | `chgt_dir`, `rdv` |
| **Quantitative** | **Discrète** | Valeurs isolées, souvent des comptages | `effectif` |
| **Quantitative** | **Continue** | Toute valeur d'un intervalle, en principe (même enregistrée arrondie) | `ca_total_FL`, `ca_export_FK` (à confirmer), `endettement`, `evo_benefice`, `ratio_benef`, `evo_effectif`, `age` (enregistré en entiers) |

Un **code numérique** n'est pas forcément quantitatif : `dept` est nominale, `rdv` et `chgt_dir` sont binaires.

### Graphiques et distributions
- Représenter la **distribution de chaque variable** : diagramme en barres (catégorielle), histogramme, etc. (quantitative).
- Identifier le **type de distribution** : la loi catégorielle adaptée, ou pour une variable quantitative une loi normale, de puissance, etc.

### Les lois des variables catégorielles

| Loi | Ce qu'elle décrit | Paramètres | Usage ici |
|---|---|---|---|
| **Bernoulli** | La valeur 0/1 d'**un** individu | p = P(X = 1) | Variables **binaires** |
| **Binomiale** | Le **nombre de 1** parmi n individus | n, p | Comptage tiré d'une variable binaire (exemple : nombre de rendez-vous parmi n entreprises) |
| **Catégorielle** (Bernoulli généralisée) | La modalité d'**un** individu parmi k | p₁, …, pₖ avec ∑ pᵢ = 1 | Variables **nominales** et **ordinales** |
| **Multinomiale** | Les **effectifs des k modalités** parmi n individus | n, p₁, …, pₖ | Tableau d'effectifs d'une variable à k modalités |
| **Uniforme discrète** (cas particulier de la loi catégorielle) | Toutes les modalités sont **équiprobables** | pᵢ = 1 / k | **Référence** à laquelle comparer la répartition observée |
| **Zipf** (exploratoire, facultative) | La fréquence en fonction du **rang** de la modalité | Exposant s | Seulement avec beaucoup de modalités (exemple : `dept`) |

- La **binomiale** et la **multinomiale** portent sur des **comptages** et supposent des individus indépendants, avec les mêmes probabilités.
- Pour une variable **ordinale**, aucune des lois ci-dessus n'utilise l'ordre à elle seule : l'ordre s'analyse avec les **fréquences cumulées** et la **classe médiane**.
- Une **loi normale** n'a pas de sens pour une variable nominale. La forme d'un diagramme en barres dépend de l'ordre choisi pour les barres.

### Ce qu'il faut discuter et tester

| Type | À discuter | Test possible |
|---|---|---|
| **Binaire** | Proportion de 1, déséquilibre | Test binomial d'une valeur de p (exemple : p = 0,5). Il teste p, **pas** la loi de Bernoulli. |
| **Nominale** | Concentration, modalités dominantes ou rares, proximité avec l'uniforme | χ² d'ajustement à l'uniforme, avec la taille de l'écart (w de Cohen) |
| **Ordinale** | En plus : fréquences cumulées, classe médiane, concentration d'un côté ou de l'autre | χ² d'ajustement à l'uniforme (il ignore l'ordre) |
| **Quantitative** | Forme, asymétrie, traîne, valeurs extrêmes | Tests de normalité ; ajustement d'autres lois (log-normale, exponentielle, puissance) |

Un test peut **rejeter** une loi ; ne pas la rejeter ne la **prouve** pas.

---

## 3. Analyse descriptive bivariée

| Paire | Description et graphiques | Mesure d'association |
|---|---|---|
| **Numérique × numérique** | Nuage de points | Pearson, Spearman, Kendall |
| **Catégorielle × catégorielle** | Table de contingence, matrice en couleurs / carte de chaleur | Mesure d'association |
| **Catégorielle × numérique** (ou l'inverse) | Boîtes à moustaches (*boxplots*), etc. : catégorielle en abscisse (x), numérique en ordonnée (y) | Mesure d'association adaptée à ce type de paire |

---

## 4. Nettoyage
Une fois les données analysées, **les nettoyer**.

### Valeurs manquantes ou erronées
Il faut **traiter** les valeurs manquantes ou erronées.

| Approche | Méthode |
|---|---|
| **Suppression** | Supprimer des **colonnes** ou des **lignes**. Éviter de supprimer des lignes s'il n'y en a déjà pas beaucoup au départ. |
| **Remplacement par une statistique** | Remplacer la valeur par une statistique. |
| **Symbole spécifique** (variables catégorielles) | Remplacer la valeur par un symbole spécifique qui **signale l'absence d'information**. |
| **Tirage aléatoire** | Remplacer la valeur par un tirage aléatoire qui **respecte la distribution d'origine**. |

---
---

## Compléments (ajoutés, ne figurant pas dans les notes d'origine)

### A. Demandé aussi par le sujet (partie 3, « Préparation »)

**Analyse univariée**
- Discuter le codage, notamment s'il paraît inapproprié.
- Calculer aussi, selon la nature, les minimum, maximum et autres statistiques pertinentes.
- Chercher les valeurs manquantes, aberrantes ou erronées.
- Comparer ensuite les variables pour lesquelles une comparaison est pertinente.

**Analyse bivariée**
- Étudier **toutes les paires** de variables de la table.
- Discuter chaque graphique et chaque mesure, en les confrontant, et dire si la valeur est **statistiquement significative**.
- S'attarder sur les paires fortement associées et sur les associations (ou absences d'association) inattendues.

**Nettoyage**
- Traiter les problèmes identifiés, y compris les variables redondantes.
- Choisir entre **suppression** (perte d'information) et **substitution** (risque de biais), éventuellement avec une source externe.
- **Justifier** chaque choix.
- **Réitérer** l'exploration après nettoyage, jusqu'à ne plus détecter de problème.
- **Automatiser** la génération des graphiques et des statistiques.

### B. Propositions de méthode (à confirmer avec le cours)

**Mesures d'association**

| Paire | Mesures possibles | Remarques |
|---|---|---|
| Num × num | Pearson, Spearman, Kendall | Pearson : relation **linéaire**, sensible aux valeurs extrêmes. Spearman et Kendall : relation **monotone**, calculés sur les rangs. |
| Cat × cat | Test du χ², **V de Cramér** | Le χ² teste l'indépendance (vérifier les effectifs attendus) ; le V mesure la force, de 0 à 1. |
| Cat × num | **Rapport de corrélation η²** ; tests : ANOVA ou **Kruskal-Wallis** (Student ou Mann-Whitney pour 2 groupes) | η² mesure la force ; les tests évaluent la significativité. Vérifier les hypothèses de chaque test. |

**Traitement des valeurs manquantes**
- Statistiques usuelles : **médiane** (plus robuste aux valeurs extrêmes) ou moyenne pour une variable quantitative ; **mode** pour une variable catégorielle. Remplacer par une seule valeur concentre la distribution et réduit sa dispersion.
- Le tirage aléatoire se fait parmi les valeurs **observées et valides**, avec une **graine fixée** pour que le script soit reproductible. Tiré indépendamment pour chaque variable, il préserve à peu près sa distribution mais peut affaiblir ses liens avec les autres.
- Avant de choisir, vérifier si l'absence est **liée à d'autres variables**.
- Une valeur erronée peut d'abord être marquée comme manquante, puis traitée.

**Points d'attention**
- Avec plus de 100 000 lignes, même une association très faible peut être significative : regarder aussi la **force** de l'association, pas seulement la p-valeur.
- Avec autant de points, un nuage devient illisible : utiliser de la transparence, une carte de densité (*hexbin*) ou une échelle logarithmique si elle est adaptée.
- **Vocabulaire :** la table de contingence croise **deux** variables (partie 3). Pour une seule variable (partie 2), on parle plutôt de **tableau d'effectifs et de fréquences** : à confirmer avec l'enseignant.
- Pour une variable catégorielle seule, un **diagramme en barres** montre sa distribution.
- Pour une variable **ordinale**, respecter l'ordre des modalités ; les mesures sur les rangs peuvent alors être pertinentes.
- Un code numérique n'est pas forcément quantitatif (exemple : `dept`).
- Un histogramme seul ne suffit pas à établir une loi : contrôler une loi normale avec un **QQ-plot** ; repérer une loi de puissance sur un graphique **log-log**, puis la comparer à d'autres lois à longue traîne (log-normale, par exemple).
