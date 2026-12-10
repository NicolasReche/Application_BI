# Journal de projet — Prospection d'une compagnie d'assurances

**ECUE Application Business Intelligence** (M2 IA, 2026/27) — Enseignant : Vincent Labatut

---

## 📍 Point de reprise

- **Dernière mise à jour :** 10/12/2026 (page Notion « Analyses bivariées » : catégorielle × catégorielle remplie ; les deux autres sous-pages restent « À traiter. » ; écart R8 à résoudre en relançant les notebooks)
- **Où on en est :** analyse univariée réalisée pour les 18 variables ; interprétations à relire.
- **Jeu de données propre (08/12/2026, R13) :** `DATA/cleaned/base_prospect_propre.xlsx` (nettoyage du binôme + doublons retirés + `ca_export_FK` complété), à relire avec la feuille `a_savoir`.
- **Typologie (08/12/2026) :** vérifiée, comparaison K-means / CAH et robustesse ajoutées ([notebook](notebooks/clustering/01_typologie.ipynb), R14, R16 puis R17 : rang seulement sur les variables asymétriques, notebook recentré sur le sujet) ; à relire et à valider (choix de K-means comme référence, k = 3).
- **Prochaine action :** relire la typologie (R17), puis la classification supervisée interprétable ; relire les analyses, confirmer les définitions douteuses ; relire les 45 interprétations paire par paire et valider les propositions de traitement de R8 (catégoriel × catégoriel), puis numérique × numérique et catégorielle × numérique.

---

## 📊 Tableau d'avancement

Statuts : 🟢 terminé · 🟡 en cours · ⚪ à faire

| Phase | Tâche | Statut |
|---|---|---|
| 1. Analyse | Nature et codage des variables | 🟢 (18/18) |
| | Analyse univariée | 🟢 (18/18) |
| | Analyse bivariée | 🟡 (cat × cat : [méthode](notebooks/analyse_bivariee/cat_x_cat/METHODE.md), [outils](scripts/outils_bivarie.py) et 6 notebooks par type de paire exécutés, interprétations et conclusions rédigées, **à relire** ; num × num et cat × num à faire) |
| 2. Nettoyage | Traitement des valeurs manquantes et erronées | ⚪ |
| | Réitération de l'exploration | ⚪ |
| 3. Rendez-vous | Taux de pénétration et cartes | ⚪ |
| 4. Typologie | Clustering et profils | 🟡 (K-means et CAH, 3 profils caractérisés pour les deux méthodes, croisés avec `rdv`, `code_cr`, `dept`, robustesse testée (R14, R16) ; à relire) |
| 5. Prédiction | Prédiction de `rdv` et du profil | ⚪ |
| 6. Implémentation | Script(s) exécutant tout le traitement | ⚪ |

---

## 📋 Cadre du projet

---

## 🔬 Résultats et analyses

### R1. `code_cr` — caisse régionale (26/11/2026)

[Notebook](notebooks/analyse_univariee/01_code_cr.ipynb)

- **Nature et codage :** catégorielle nominale, codée par un sigle en texte.
- **10 modalités**, aucune valeur manquante. **Mode : GRAA.**

| Caisse | Effectif | Fréquence |
|---|---|---|
| GRAA | 24 631 | 22,69 % |
| GPVL | 19 799 | 18,24 % |
| GNE | 12 333 | 11,36 % |
| GOC | 11 380 | 10,48 % |
| GAM | 10 433 | 9,61 % |
| GGE | 9 809 | 9,03 % |
| GSUD | 6 734 | 6,20 % |
| GCA | 6 562 | 6,04 % |
| GCM | 5 184 | 4,77 % |
| GALS | 1 711 | 1,58 % |
| **Total** | **108 576** | **100 %** |

**Analyse :** répartition déséquilibrée ; GRAA et GPVL regroupent 40,9 % des entreprises, et GRAA en compte environ 14 fois plus que GALS. Ces effectifs ne disent rien de la performance des caisses. Aucun nettoyage nécessaire à ce stade.

### R2. Synthèse univariée des autres variables (26/11/2026)

Données brutes, aucun nettoyage. Détails, graphiques et interprétations dans chaque notebook.

| Variable | Nature retenue | Résultat principal |
|---|---|---|
| [`dept`](notebooks/analyse_univariee/02_dept.ipynb) | Catégorielle nominale | 88 départements, aucun manquant ; mode 69 (5,92 %) |
| [`effectif`](notebooks/analyse_univariee/03_effectif.ipynb) | Quantitative discrète | médiane 21, moyenne 39,07, max 15 783 ; très longue traîne |
| [`ca_total_FL`](notebooks/analyse_univariee/04_ca_total_FL.ipynb) | Quantitative continue | médiane 2 383, moyenne 7 071,65 ; 5 négatifs, 175 nuls ; allure proche du log-normal |
| [`ca_export_FK`](notebooks/analyse_univariee/05_ca_export_FK.ipynb) | Quantitative continue (à confirmer) | médiane 1 ; 45,6 % à 1, 19,4 % à 0 ; 6 477 manquants ; 205 négatifs |
| [`risque`](notebooks/analyse_univariee/06_risque.ipynb) | Catégorielle ordinale | mode 14 (46,82 %) ; 936 manquants ; 2 435 en classe 1-6 |
| [`endettement`](notebooks/analyse_univariee/07_endettement.ipynb) | Quantitative continue | médiane 0,365 ; 939 négatifs, 152 au-dessus de 1 ; queue extrême à gauche |
| [`evo_benefice`](notebooks/analyse_univariee/08_evo_benefice.ipynb) | Quantitative continue | médiane 0,163, moyenne 1,48 ; de −1 763,74 à 3 334,32 ; pic entre 0,14 et 0,19 |
| [`ratio_benef`](notebooks/analyse_univariee/09_ratio_benef.ipynb) | Quantitative continue | médiane 3,11 ; 196 au-delà de 100 en valeur absolue ; incohérence quand CA = 0 |
| [`evo_effectif`](notebooks/analyse_univariee/10_evo_effectif.ipynb) | Quantitative continue | médiane 0 ; 29,0 % de zéros ; max 239,6 ; 2 valeurs sous −1 |
| [`evo_risque`](notebooks/analyse_univariee/11_evo_risque.ipynb) | Ordinale (valeurs entières) | mode 0 (65,59 %) ; 1 538 manquants |
| [`age`](notebooks/analyse_univariee/12_age.ipynb) | Quantitative | médiane 20, moyenne 22,64 ; max 124 ; asymétrie modérée à droite |
| [`type_com`](notebooks/analyse_univariee/13_type_com.ipynb) | Catégorielle nominale | mode Pôle urbain (65,82 %) ; 1 079 manquants |
| [`activite`](notebooks/analyse_univariee/14_activite.ipynb) | Catégorielle nominale | 11 secteurs, aucun manquant ; mode Commerce Autres (14,13 %) |
| [`actionnaire`](notebooks/analyse_univariee/15_actionnaire.ipynb) | Catégorielle nominale | mode « pas d'actionnaire » (53,65 %), aucun manquant |
| [`forme_jur_simpl`](notebooks/analyse_univariee/16_forme_jur_simpl.ipynb) | Catégorielle nominale | mode SARL (44,27 %), 9 modalités dont 3 très rares |
| [`chgt_dir`](notebooks/analyse_univariee/17_chgt_dir.ipynb) | Catégorielle binaire | 0 : 55,23 % ; 1 : 11,83 % ; 32,94 % manquants |
| [`rdv`](notebooks/analyse_univariee/18_rdv.ipynb) | Catégorielle binaire | 10,33 % de rendez-vous acceptés ; classes très déséquilibrées |

**Types de distribution (lecture visuelle ; résultats des tests en R3)**

| Variable | Constat |
|---|---|
| `effectif` | Non normale ; longue traîne (loi de puissance rejetée par le test, voir R3) |
| `ca_total_FL` | Non normale ; proche du log-normal (valeurs > 0), queue lourde |
| `ca_export_FK` | Masses en 0 et 1 + longue traîne ; aucune loi usuelle |
| `endettement` | Centre proche d'une cloche ; queue extrême à gauche |
| `evo_benefice` | Pic central, queues lourdes des deux côtés |
| `ratio_benef` | Pic, saut autour de 0, queues très lourdes |
| `evo_effectif` | Pic en 0 ; partie positive à peu près log-normale |
| `age` | Asymétrie modérée à droite ; non normale |

**Principaux points à investiguer avant nettoyage**
1. `chgt_dir` : 32,94 % de manquants.
2. `ca_export_FK` : 45,6 % de valeurs présentes égales à 1 ; 205 négatifs ; 523 exports > CA total ; définition à confirmer.
3. `ratio_benef` : 175 lignes à CA nul ont pourtant un ratio entre 2,03 et 4,51.
4. `ca_total_FL` : valeur 1318 répétée 545 fois ; 5 négatifs.
5. `evo_benefice` : 11 217 valeurs concentrées entre 0,14 et 0,19.
6. `endettement` : 152 ratios supérieurs à 1.
7. `risque` : 2 435 entreprises en classe 1-6.
8. `evo_effectif` : 2 valeurs sous −1.

### R3. Type, loi et tests statistiques (26/11/2026)

Seuil 5 % (10 % pour la loi de puissance). Un test peut rejeter une loi ; il ne la prouve pas.

**Variables catégorielles** (χ² d'ajustement à l'uniforme ; test binomial p = 0,5 pour les binaires)

| Variable | Type et loi | Résultat |
|---|---|---|
| `code_cr` | Nominale, loi catégorielle | Uniforme rejetée, w = 0,600 |
| `dept` | Nominale, loi catégorielle | Uniforme rejetée, w = 0,876 |
| `risque` | Ordinale ; classe médiane 11-13 | Uniforme rejetée, w = 0,841 |
| `evo_risque` | Ordinale ; classe médiane 0 | Uniforme rejetée, w = 1,796 |
| `type_com` | Nominale, loi catégorielle | Uniforme rejetée, w = 0,975 |
| `activite` | Nominale, loi catégorielle | Uniforme rejetée, w = 0,422 |
| `actionnaire` | Nominale, loi catégorielle | Uniforme rejetée, w = 0,787 |
| `forme_jur_simpl` | Nominale, loi catégorielle | Uniforme rejetée, w = 1,406 |
| `chgt_dir` | Binaire, Bernoulli(p ≈ 0,176 parmi les renseignées) | p = 0,5 rejeté |
| `rdv` | Binaire, Bernoulli(p ≈ 0,103) | p = 0,5 rejeté |

**Variables numériques** (normale, log-normale et exponentielle comparées sur les valeurs > 0 ; toutes rejetées)

| Variable | Normalité (toutes valeurs) | Loi la plus proche (D) | Loi de puissance sur la queue |
|---|---|---|---|
| `effectif` | Rejetée | Log-normale (0,098) | Rejetée |
| `ca_total_FL` | Rejetée | Log-normale (0,057) | Rejetée |
| `ca_export_FK` | Rejetée | Log-normale (0,341, mauvais ajustement) | Non rejetée (0,9 % des valeurs > 0) |
| `endettement` | Rejetée | Normale (0,039) | Rejetée |
| `evo_benefice` | Rejetée | Log-normale (0,099) | Rejetée |
| `ratio_benef` | Rejetée | Log-normale (0,093) | Rejetée |
| `evo_effectif` | Rejetée | Log-normale (0,064) | Rejetée de peu (p = 0,085) |
| `age` | Rejetée | Log-normale (0,059) | Non rejetée (111 valeurs, 0,1 %) |

La loi de puissance suit la méthode de Clauset, Shalizi et Newman (2009), implémentée dans [`outils_univarie.py`](scripts/univarie/outils_univarie.py) (200 répétitions, version continue, x_min cherché sur une grille).

### R4. Valeurs manquantes (26/11/2026)

[Notebook](notebooks/analyse_valeurs_manquantes.ipynb)

| Attribut | Manquants | Part | Constat principal |
|---|---|---|---|
| `chgt_dir` | 35 766 | 32,94 % | Lié à la forme juridique (V = 0,566) : manque pour 69,43 % des SAS |
| `ca_export_FK` | 6 477 | 5,97 % | Lié à la forme juridique (V = 0,809) : manque pour 99,83 % des affaires personnelles |
| `evo_risque` | 1 538 | 1,42 % | Manque souvent avec l'export (48,8 % des cas) |
| `type_com` | 1 079 | 0,99 % | 94,4 % entre les lignes 50 000 et 71 000 |
| `risque` | 936 | 0,86 % | 96,0 % entre les lignes 32 000 et 50 000 |

- 13 attributs sont complets. 42 973 lignes (39,58 %) ont au moins un manquant.
- Tout supprimer ferait perdre 4 075 des 11 213 rendez-vous.
- `chgt_dir` et `ca_export_FK` ne sont pas manquants complètement au hasard ; MAR et MNAR ne peuvent pas être départagés avec ces données.

### R5. Contrôles croisés et confrontation au sujet (03/12/2026)

Données brutes, aucun nettoyage. Complète R2 (points à investiguer).

| Constat | Chiffres | Statut |
|---|---|---|
| Note `risque` inférieure à 7, alors que le sujet suppose « au moins 7 » | 2 435 en classe 1-6 | Contradiction avec le sujet |
| `ratio_benef` non nul alors que CA = 0 (formule du sujet : 100 × bénéfice / CA, indéfinie) | 175 sur 175 | Incohérence certaine |
| `endettement` > 1 (capitaux propres supérieurs au total du bilan) | 152 | Suspect ; les 939 négatifs restent possibles (capitaux propres négatifs) |
| Export supérieur au CA total | 523, dont 400 avec un export différent de 1 | Incohérent |
| `ca_export_FK` annoncé comme une « part » mais contenant des montants ; 46 606 valeurs égales à 1 ; 205 négatifs | – | Définition à confirmer |
| `evo_effectif` < −1 (baisse de plus de 100 %, si c'est une fraction) | 2 | Erroné sous cette hypothèse |
| Lignes strictement identiques | 55 doublons (108 lignes concernées) | Vrais doublons ou homonymes : indécidable sans identifiant |
| Départements absents : 20, 22, 29, 35, 44, 49, 56 | 88 présents | À expliquer (caisses non incluses ? hypothèse) |
| Département réparti sur deux caisses | dept 40 (2 caisses) | À vérifier |

- Taux de rendez-vous selon que la valeur manque ou non : `chgt_dir` 8,71 % / 11,12 % ; `ca_export_FK` 13,68 % / 10,11 % ; `evo_risque` 12,55 % / 10,30 % (manquant / renseigné). L'absence n'est donc pas neutre pour `rdv` (écarts descriptifs, non testés).
- Lignes en anomalie affichées dans les notebooks [05](notebooks/analyse_univariee/05_ca_export_FK.ipynb), [06](notebooks/analyse_univariee/06_risque.ipynb), [07](notebooks/analyse_univariee/07_endettement.ipynb) et [09](notebooks/analyse_univariee/09_ratio_benef.ipynb).
- Limite : « erroné » n'est affirmé que lorsqu'une définition du sujet est violée.

### R6. Lignes en anomalie : `dept`, `ca_total_FL`, `ca_export_FK`, `age`, `actionnaire` (07/12/2026)

Lignes affichées dans les notebooks [02](notebooks/analyse_univariee/02_dept.ipynb), [04](notebooks/analyse_univariee/04_ca_total_FL.ipynb), [05](notebooks/analyse_univariee/05_ca_export_FK.ipynb), [12](notebooks/analyse_univariee/12_age.ipynb) et [15](notebooks/analyse_univariee/15_actionnaire.ipynb). Données non modifiées.

| Variable | Résultat | Lecture |
|---|---|---|
| `dept` | 7 numéros absents (20, 22, 29, 35, 44, 49, 56) ; dept 40 : 352 lignes en GOC, 195 en GCA | Répartition nette entre deux caisses : pas nécessairement une erreur |
| `ca_total_FL` | 5 négatifs, 175 nuls (effectif médian 19), 545 valeurs à 1318 (12 effectifs distincts) | À examiner au nettoyage |
| `ca_export_FK` | 46 606 valeurs à 1 (45,6 % des renseignées), 205 négatifs, 22 106 valeurs > 100 | Montants et non parts |
| `age` | 6 entreprises de plus de 100 ans, maximum 124 | Rare, pas considéré comme erroné |
| `actionnaire` | « pas d'actionnaire » : 97,2 % des affaires personnelles, 67,9 % des SARL, 35,5 % des SAS | Cohérent pour les affaires personnelles ; ambigu surtout pour les sociétés (hypothèse) |

### R7. Valeurs répétées de `ca_total_FL` (07/12/2026)

| Valeur | Occurrences | Moyenne des 20 entiers voisins | Valeur / montant rond |
|---|---|---|---|
| 791 | 206 | 29,1 | 791 / 750 ≈ 1,0547 |
| 1318 | 545 | 31,5 | 1318 / 1250 = 1,0544 |
| 1450 | 162 | 29,5 | 1450 / 1375 ≈ 1,0545 |
| 1581 | 138 | 25,4 | 1581 / 1500 = 1,0540 |

2636 (125 occurrences) donne aussi 2636 / 2500 = 1,0544.

- **Constat :** ces pics correspondent à des montants ronds multipliés par un même coefficient (≈ 1,054).
- **Hypothèse non prouvée :** CA estimé à partir de tranches (milieu de tranche), puis revalorisé. Les montants « ronds » ont été choisis après observation.

### R8. Bivarié catégoriel × catégoriel : résultats et propositions de traitement (07/12/2026)

Source : les 6 notebooks de [`cat_x_cat/`](notebooks/analyse_bivariee/cat_x_cat/), données **après nettoyage** (108 576 lignes ; 72 810 quand `chgt_dir` intervient). Les p-valeurs sont toutes ≈ 0 avec cet effectif : on juge la force (V de Cramér, ε², τ-b).

**Résultats (obtenus par exécution) :**
- **`dept` ≈ `code_cr`** : V = 0,998 ; 87 départements sur 88 n'appartiennent qu'à une seule caisse régionale, une caisse en couvre de 2 à 14.
- **`dept` × `type_com`** : V = 0,298 (les 4 types existent dans chaque département ; leur proportion varie). `forme_jur_simpl` × `actionnaire` : V = 0,235, mais conditions du χ² non respectées (modalités rares).
- **`rdv`** : aucune variable catégorielle n'est fortement liée (V de 0,052 à 0,096 ; `evo_risque` : aucune association, p = 0,67 ; `chgt_dir` : V = 0,012, non significatif après Bonferroni sur 45 paires). Les taux de `rdv` vont de 5,81 % (dépt 75) à 34,94 % (dépt 48, 166 lignes) ; les taux extrêmes viennent de petites modalités (Coop. agricole : 28,72 % sur 94 lignes).
- **`risque` × `rdv`** non monotone : classe « 7 » à 14,07 %, les autres de 9,49 % à 11,92 %.
- **`risque` × `evo_risque`** : V = 0,229, ρ = 0,213, γ = 0,302 (association moyenne, positive).
- **Sens de lecture (correction du 07/12/2026)** : d'après la consigne, 7 = risque élevé et 14 = risque faible. Un signe positif avec `risque` va donc vers les entreprises **moins** risquées ; le changement de dirigeant (`chgt_dir`) est un peu plus fréquent chez les plus risquées. Le sens d'`evo_risque` n'est pas précisé par la consigne : à vérifier.
- **Conditions du χ² non respectées** pour 4 paires du notebook 01 (via `forme_jur_simpl`), 5 du 02 et 1 du 05 (modalités rares de `forme_jur_simpl` et d'`evo_risque`).

**Propositions de traitement (non appliquées, à valider par l'étudiant) :**
1. Ne garder qu'une des deux variables `dept` / `code_cr` dans les modèles (ou regrouper les départements) ; le sujet les exclut déjà du clustering (correction du 07/12/2026).
2. Regrouper les modalités rares : `forme_jur_simpl` (22, 24 et 94 lignes) et les extrémités d'`evo_risque` (−4 : 30 lignes, −3 : 156).
3. Garder le manque de `chgt_dir` (32,94 %) visible plutôt que l'imputer au hasard (il dépend de la forme juridique, R4).
4. Mesurer l'effet de l'imputation aléatoire de `risque` / `evo_risque` / `type_com` sur les associations (**hypothèse** : elle les affaiblit).
5. Garder `risque` en classes : sa relation avec `rdv` n'est pas monotone.

**Limites :** les 45 interprétations paire par paire sont rédigées dans les notebooks (07/12/2026) à partir des tableaux, résidus et taux affichés ; elles ne sont pas relues par l'étudiant ; une association n'est pas une cause ; deux lectures sont des **hypothèses** (SAS = filiales de groupes, effet de plafond de la classe 14 sur `evo_risque`) ; chaque variable seule explique peu `rdv` (V < 0,1), l'intérêt est dans le multivarié.

---


### R9. Sens d'`evo_risque` (07/12/2026)

Le sujet définit `evo_risque` comme « évolution du risque » sans préciser le signe. Contrôle sur les **données brutes** ([script](scripts/verifier_sens_evo_risque.py)) :

| `evo_risque` | lignes | en perte (`ratio_benef` < 0) | bénéfice en baisse (`evo_benefice` < 0) |
|---|---|---|---|
| −3 | 154 | 51,95 % | 79,87 % |
| −1 | 10 074 | 19,43 % | 55,77 % |
| 0 | 71 215 | 5,69 % | 35,63 % |
| +1 | 12 063 | 4,87 % | 28,69 % |
| +4 | 804 | 0,87 % | 12,06 % |

**Lecture :** les valeurs négatives vont avec des pertes et des bénéfices en baisse : **`evo_risque` positif = amélioration** de la santé financière. Le même contrôle retrouve le sens connu de `risque` (en perte : 24,40 % en classe « 7 », 0,26 % en « 14 »).

**Limites :** sens **déduit** d'associations, non énoncé par le sujet (à confirmer avec l'enseignant) ; l'échelle exacte d'`evo_risque` reste inconnue ; la classe « 1-6 » (14,70 % en perte, moins que « 7 ») ne suit pas l'ordre attendu. Ce résultat remplace les mentions « sens à vérifier » ci-dessus.

---

### R10. Typologie des entreprises : 3 profils (08/12/2026)

Source : [`01_typologie.ipynb`](notebooks/clustering/01_typologie.ipynb), [`outils_clustering.py`](scripts/outils_clustering.py), données nettoyées (108 576 lignes). `code_cr`, `dept` et `rdv` non utilisés pour construire les groupes (14 variables, ACP : 11 composantes, 80 % de la variance).

- **Choix de k :** silhouette faible partout (0,146 au mieux) : pas de groupes naturellement séparés. k = 3 retenu (silhouette 0,124 ; stabilité ARI 0,98).
- **K-means contre CAH de Ward :** même profil pour 76,1 % des entreprises (ARI = 0,439).

| Profil | Part | Description | `rdv` K-means | `rdv` CAH |
|---|---|---|---|---|
| 1 | 35,1 % | indépendantes en bonne santé (93,3 % en classe « 14 ») | 10,45 % | 10,23 % |
| 2 | 34,4 % | petites structures au risque plus élevé (médiane 14 salariés, 75,9 % sans actionnaire) | 13,10 % | 12,93 % |
| 3 | 30,5 % | plus grandes, de groupe (69,0 %), exportatrices (63,5 %) (médiane 46 salariés) | 7,06 % | 7,82 % |

- **Homogénéité :** aucun profil homogène pour `code_cr` ou `dept` (entropie 0,90 à 0,93) ; V = 0,144 (`code_cr`), 0,182 (`dept`), 0,080 (`rdv`). Dans l'autre sens : 62,2 % de GALS en profil 3, 54,4 % de GOC en profil 2.

**Limites :** groupes qui se recouvrent ; résultats dépendants de la préparation (poids égal des variables, `chgt_dir` écarté, `exporte` = export > 1, « 1-6 » placé avant « 7 ») et des imputations aléatoires ; pas encore relu par l'étudiant.

---

### R11. Imputation des manquants de `ca_export_FK` et typologie recalculée (08/12/2026)

- **Nettoyage** ([script](scripts/univarie/nettoyage_des_donnees.py)) : 6 477 manquants tirés au sort parmi les valeurs observées entre 0 et le CA total, sans dépasser le CA total de la ligne, avec un générateur séparé. Seul `ca_export_FK` change ; **plus aucune valeur manquante** dans le fichier nettoyé (hors modalité « Non renseigné » de `chgt_dir`).
- Valeurs imputées : 21,8 % à 0, 48,8 % à 1, 29,4 % > 1 (observées : 19,4 %, 45,6 %, 34,7 %).
- **Typologie (remplace les chiffres de R10)** : profils de 34,7 %, 34,4 % et 30,8 % ; `rdv` 10,52 %, 13,08 %, 7,04 % (CAH : 9,44 %, 13,55 %, 8,07 %) ; accord K-means / CAH 80,5 % (ARI 0,545) ; V avec `code_cr` 0,142, `dept` 0,181, `rdv` 0,080. Descriptions des profils inchangées.

**Limites :** les manques concernaient presque toutes les affaires personnelles, qui reçoivent ainsi des exportations tirées d'autres formes juridiques (information artificielle) ; aucune indicatrice de manque ajoutée (le profil en recommande une) ; les 727 erreurs métier ne sont pas traitées.

---

### R12. Doublons supprimés, imputation de `risque` / `evo_risque` corrigée, indicatrices de manque (08/12/2026)

Source : [script de nettoyage](scripts/univarie/nettoyage_des_donnees.py). **Le fichier nettoyé a désormais 108 521 lignes et 20 colonnes ; les chiffres de R12 remplacent ceux obtenus sur 108 576 lignes.**

- **Doublons :** 55 lignes identiques sur les 18 colonnes (51 paires, 2 triplets) supprimées avant tout tirage. Le taux de `rdv` passe de 10,33 % à 10,29 % (la plupart des copies retirées avaient `rdv` = 1).
- **Imputation conditionnelle :** `risque` et `evo_risque` tirés l'un en fonction de l'autre : 0 combinaison absente des données d'origine (13 auparavant).
- **Indicatrices :** `evo_risque_manquant` (1 538 lignes à 1) et `ca_export_FK_manquant` (6 477). `rdv` : 12,55 % contre 10,25 % ; 13,68 % contre 10,07 %.
- **Effet sur le bivarié :** écart maximal de V de 0,005 (`risque` × `evo_risque` : 0,229 → 0,234) ; aucune condition du χ² ne change ; 43 paires significatives sur 45.
- **Typologie :** profils de 35,1 %, 34,4 % et 30,5 % ; `rdv` 10,40 %, 13,07 %, 7,03 % ; accord K-means / CAH 77,3 % (ARI 0,487). Descriptions inchangées.

**Limites :** sans identifiant d'entreprise, deux lignes identiques sont supposées être la même entreprise (hypothèse) ; les textes des notebooks bivariés `00` à `06` n'ont pas été réécrits (note en tête) ; les indicatrices ne sont pas encore utilisées dans la typologie ; erreurs métier (export < 0 ou > CA) non traitées.

> **R12 est remplacé par R13** (retour au traitement du binôme pour `risque` et `evo_risque`, décision de l'étudiant).

---

### R13. Retour au nettoyage du binôme, avec trois ajouts, et classeur Excel unique (08/12/2026)

Source : [script de nettoyage](scripts/univarie/nettoyage_des_donnees.py), [script du classeur](scripts/univarie/exporter_base_propre.py), classeur `DATA/cleaned/base_prospect_propre.xlsx`. **Remplace R12.**

- **Décision de l'étudiant :** annuler l'imputation conditionnelle de `risque` / `evo_risque` et l'indicatrice `evo_risque_manquant` ; reprendre exactement le traitement du binôme (`risque`, `evo_risque`, `type_com` : tirage aléatoire simple ; `endettement` hors [-1, 1] retiré au sort ; `chgt_dir` manquant → « Non renseigné ») ; ne garder que trois ajouts : manquants de `ca_export_FK` remplis (comme en R11), colonne `ca_export_FK_manquant`, suppression des 55 doublons exacts.
- **Méthode :** les doublons sont repérés sur les données brutes, mais retirés en fin de traitement, pour que les tirages du binôme restent identiques ; l'imputation de `ca_export_FK` utilise son propre générateur (graine 43).
- **Fichier nettoyé :** 108 521 lignes, 19 colonnes, 0 valeur manquante, 0 doublon sur les 18 colonnes d'origine. **Vérifié par le calcul :** toutes les colonnes hors `ca_export_FK` sont identiques au fichier du binôme (version Git `HEAD`) pour les mêmes lignes, sauf 80 des 217 valeurs tirées d'`endettement`, qui diffèrent au 16ᵉ chiffre (écart ≤ 6 × 10⁻¹⁶, dû à la version de NumPy) ; `ca_export_FK` et `ca_export_FK_manquant` sont identiques à R12 (6 477 lignes à 1).
- **Classeur Excel** (`base_prospect_propre.xlsx`) : feuille `donnees` (le fichier nettoyé), feuille `traitements` (par variable : manquants d'origine, traitement, valeurs modifiées, source), feuille `a_savoir` (13 points vérifiés, dont : `endettement` traité autrement que le recommande son profil, 872 valeurs négatives restantes ; 727 exports < 0 ou > CA total ; 5 CA < 0 ; 2 `evo_effectif` < −1 ; « Non renseigné » recommandé pour `risque` et `type_com` et indicatrice + 0 pour `evo_risque`, non appliqués).
- **Bivarié** (8 notebooks relancés sans erreur) : par rapport au fichier du binôme, écart maximal de V de 0,001 et aucune condition du χ² ne change ; `risque` × `evo_risque` V = 0,229 (0,234 en R12) ; 43 paires significatives sur 45 (`evo_risque` × `rdv` : p = 0,64). Textes du `07` et note en tête des `00` à `06` mis à jour.
- **Typologie** (relancée sans erreur, remplace R12) : profils de 35,1 %, 34,4 % et 30,5 % ; `rdv` 10,40 %, 13,08 %, 7,01 % (CAH : 9,05 %, 13,69 %, 8,94 %) ; accord K-means / CAH 72,9 % (ARI 0,430) ; stabilité de k = 3 : ARI 0,981 ; V avec `code_cr` 0,143, `dept` 0,182, `rdv` 0,080. Descriptions des profils inchangées.

**Limites :** le tirage simple recrée **13 lignes dont la combinaison `risque` × `evo_risque` n'existe pas dans les données brutes** (11-13 / +4, 8-10 / −3, 8-10 / +4) ; les recommandations des profils listées dans la feuille `a_savoir` ne sont pas appliquées ; les comptes des fichiers `resume_nettoyage.md` portent sur 108 576 lignes (doublons compris), ceux du classeur sur 108 521.

---

### R14. Typologie : vérification, comparaison K-means / CAH et robustesse des profils (08/12/2026)

Source : [`01_typologie.ipynb`](notebooks/clustering/01_typologie.ipynb) (sections 5 et 8 ajoutées), [`outils_clustering.py`](scripts/outils_clustering.py) (`caracteriser`, `cote_a_cote`, `accord`, `robustesse`), base finale de 108 521 lignes. Complète R13 (les chiffres de la partition de référence sont inchangés).

- **Vérification :** tous les chiffres du texte correspondent aux sorties. Corrigé : « 13 combinaisons absentes » → **13 lignes dans 3 combinaisons** ; profil 1 renommé « faible risque, bonne santé financière » (« indépendantes » était trompeur : 66,0 % sans actionnaire contre 75,9 % dans le profil 2) ; qualificatif « accord moyen » retiré ; dendrogramme et nuage de points désormais commentés (les deux premiers axes ne portent que 17 % et 14 % de la variance).
- **Dendrogramme :** la dernière fusion (hauteur ≈ 161) sépare deux familles ; les coupures en 3 et 4 groupes sont presque à la même hauteur (110 et 108).
- **Profils CAH contre K-means :** le profil 2 concorde (petites SARL sans actionnaire, risque élevé ; rdv 13,1 % et 13,7 %), le profil 1 aussi (93,3 % et 97,7 % en classe « 14 »). Divergence : la CAH coupe d'abord par le risque (son profil 3 : 4,1 % en « 14 », 51,0 % détenues par une entreprise), K-means par la taille et le groupe (son profil 3 : 44,2 % en « 14 », 69,1 % détenues par une entreprise).
- **CAH sur 3 autres échantillons de 10 000 :** 69,7 % à 89,1 % de même profil que la CAH de référence (ARI 0,40 à 0,74), 82,9 % à 87,0 % avec K-means (ARI 0,59 à 0,67), au lieu de 72,9 % ; la divergence tient donc en bonne partie à l'échantillon. Taux de rdv : profil 2 de 12,81 % à 13,46 %, profil 3 de 7,20 % à 7,63 %.
- **Robustesse (K-means, k = 3, accord avec la référence) :** + `chgt_dir` 95,8 % (ARI 0,88) ; sans `exporte` 92,9 % (0,81) ; `exporte` « inconnu » si tiré au sort 98,0 % (0,94) ; `risque` en classes sans ordre 86,5 % (0,64) ; sans ACP 99,1 % (0,97) ; poids par indicatrice 58,7 % (0,23, groupes formés sur l'export) ; numériques sans rangs 47,1 % (0,10, un groupe de 35 très grandes entreprises).
- **Taux de rdv :** dans les 5 variantes proches et le contrôle, ordre profil 2 > 1 > 3 (12,96–13,23 % ; 10,36–11,06 % ; 6,90–7,09 %). IC de Wilson de la référence disjoints (12,74–13,43 % ; 10,09–10,71 % ; 6,74–7,29 %). Avec un poids par indicatrice, le groupe des petites SARL sans actionnaire reste en tête (13,59 % contre 7,9 %).

**Interprétation :** l'ordre « petites structures indépendantes au risque élevé en tête, grandes entreprises de groupe en dernier » tient à tous les choix testés ; seule la place du profil 1 face au profil 3 dépend de la préparation et de la méthode. **Limites :** une seule graine pour K-means par variante ; CAH non refaite sur les variantes ; l'explication de la domination de l'export avec un poids par indicatrice est une hypothèse ; k = 3 non remis en cause (aucun critère ne désigne un autre k, la CAH suggérerait plutôt 2 familles).

### R15. Typologie : préparation des variables et ACP rendues visibles (09/12/2026)

Source : [`01_typologie.ipynb`](notebooks/clustering/01_typologie.ipynb) (section 1 complétée, 52 cellules, relancé sans erreur, aucun fichier image), [`outils_clustering.py`](scripts/outils_clustering.py) (`regrouper_rares`, utilisée par `preparer`, résultats inchangés). Demande de l'étudiant.

- **Avant / après :** tableau (minimum, médiane, maximum, asymétrie) et 18 histogrammes (avant coupé aux percentiles 1 % et 99 %, après). L'asymétrie passe de 54 à 156 pour `effectif`, `ca_total_FL`, `ratio_benef`, `evo_benefice` et `evo_effectif` à environ 0 ; `evo_effectif` et `evo_risque` gardent un palier (beaucoup de 0 : médiane −0,28, asymétrie 1,00 pour `evo_risque`).
- **Nominales :** tableau des 30 modalités avec leur part ; seule `forme_jur_simpl` perd des modalités (3 de moins de 1 %). 14 variables → 37 colonnes (9 numériques, 28 indicatrices) ; trois entreprises montrées avant et après.
- **ACP :** graphique de la variance par composante et de la variance cumulée avec la barre des 80 % ; 10 composantes = 77,8 %, **11 = 80,8 %** (gardées). Composante 1 (17,2 %) : taille ; composante 2 (13,9 %) : rentabilité et risque ; composante 3 (9,8 %) : endettement, âge, évolution de l'effectif (lecture des coefficients).

### R16. Typologie : le rang seulement sur les variables asymétriques ; notebook allégé (09/12/2026)

Source : [`01_typologie.ipynb`](notebooks/clustering/01_typologie.ipynb) (51 cellules, relancé sans erreur, 15 figures, aucun fichier image), [`outils_clustering.py`](scripts/outils_clustering.py) (`variables_a_rang`, `preparer(rangs="auto")`). **Remplace les chiffres de typologie de R14 et R15** (ces blocs restent pour l'historique). Décision de l'étudiant ; seuil proposé par Claude Code.

- **Préparation :** rang (puis centrage-réduction) pour les 5 numériques dont |asymétrie| > 10 : `effectif`, `ca_total_FL`, `ratio_benef`, `evo_benefice`, `evo_effectif` (asymétrie 54 à 156) ; centrage-réduction seul pour `age`, `endettement`, `evo_risque`, `risque_rang` (asymétrie < 1). Sans le rang : valeur la plus extrême à 116–190 écarts-types, 97,6 % à 100 % des entreprises entre ±1 écart-type, 10 entreprises portent 99,6 % de la variance de `ratio_benef`. Le seuil 10 est arbitraire (tout seuil entre 1 et 50 donne le même partage). 37 colonnes, 11 composantes (80,8 %).
- **Choix de k :** silhouette 0,113 (k = 3), stabilité ARI 0,975, plus petit groupe 30,5 % ; k = 3 gardé (pas de coude, aucun autre k ne ressort).
- **Profils K-means (numérotés par taille) :** 1 = faible risque, bonne santé (36,2 %, 78,2 % en classe « 14 », rdv 11,20 %) ; 2 = plus grandes, groupe, exportatrices (33,3 %, 45 salariés, rdv 6,89 %) ; 3 = petites structures au risque plus élevé (30,5 %, 3,7 % en « 14 », 11,6 % d'affaires personnelles, rdv 12,92 %). **La numérotation des profils 2 et 3 est inversée par rapport à R14.**
- **K-means / CAH :** 76,6 % de même profil (ARI 0,437) ; la CAH coupe d'abord selon l'export (95,4 % d'exportatrices dans son profil 2) ; sur 3 autres échantillons, 67,3 à 82,9 % d'accord avec la CAH de référence, 76,1 à 84,6 % avec K-means ; rdv CAH 10,33 / 7,86 / 12,73 %.
- **Robustesse :** `chgt_dir` 95,4 %, sans `exporte` 92,7 %, export « inconnu » 97,4 %, risque sans ordre 91,8 %, sans ACP 98,7 %, rang sur toutes les numériques 87,3 % (ARI 0,66), poids par indicatrice 53,1 %, aucun rang 49,9 % (35 très grandes entreprises isolées). Ordre des rdv profil 3 > 1 > 2 dans toutes les variantes proches.
- **Caisses et départements :** V = 0,136 (caisse), 0,171 (département), 0,082 (rdv) ; aucun profil homogène ; GALS à 64,6 % dans le profil 2, GOC à 46,2 % dans le profil 3.
- **Notebook allégé à la demande de l'étudiant :** suppression des tableaux redondants (tableau min/médiane/max avant-après, liste des 30 modalités, trois entreprises témoins, variance par composante) ; restent les graphiques avant/après (avec rang et sans rang), l'ACP avec la barre des 80 % et les trois courbes d'inertie, de silhouette et d'ARI (le tableau des critères, redondant, est supprimé).

### R17. Typologie : notebook recentré sur le bloc du sujet (09/12/2026)

Source : [`01_typologie.ipynb`](notebooks/clustering/01_typologie.ipynb) (38 cellules, relancé sans erreur, 12 figures, aucun fichier image). Demande de l'étudiant : ne garder que ce qui répond à la question du sujet (au moins deux méthodes comparées, profils caractérisés, répartition de `code_cr`, `dept` et `rdv`, homogénéité), de façon concise pour un exposé oral. **Aucun chiffre ne change** : les résultats de R16 restent valables.

- **Parties 1 et 2 :** tableau des critères de k remplacé par un graphique à trois courbes (inertie, silhouette, ARI ; Davies-Bouldin et part du plus petit groupe retirés à la demande de l'étudiant) ; tableaux redondants supprimés.
- **Suite :** un seul tableau côte à côte K-means / CAH pour caractériser les profils (section 4, qui remplace les anciennes sections 4 et 5) ; graphiques en barres limités à `risque`, `forme_jur_simpl`, `actionnaire`, `activite` (`type_com` et `chgt_dir` retirés, sans différence utile) ; tableaux de médianes, de moyennes et de taux de rdv par méthode supprimés (déjà dans le tableau côte à côte ou le graphique).
- **Retirés du notebook (résultats conservés dans R14 et R16, journal) :** la CAH refaite sur trois autres échantillons (67 à 83 % d'accord entre échantillons) et toute la section de robustesse aux choix de préparation (7 variantes). Ce sont des vérifications, pas une demande du sujet ; les fonctions restent dans `outils_clustering.py`.

---

## 🧭 Décisions méthodologiques

| Date | Décision | Justification | Alternative écartée |
|---|---|---|---|
| 07/12/2026 | **Pas d'étiquette « effet »** (négligeable, faible, moyenne, forte) : on cite V et on le compare entre paires (décision de l'étudiant). Les qualificatifs de ce type écrits plus haut, notamment en R8, sont retirés | Non demandé par la consigne, seuils conventionnels, lecture trompeuse (`dept` × `type_com` classée « forte » alors que le département ne permet guère de deviner le type de commune : 66,5 % → 67,8 % de bonnes réponses) | Repères de Cohen divisés par √k |
| 07/12/2026 | Sélection des associations : filtre χ² (p < 0,05 / 45), classement par V, lecture des profils et résidus, sans seuil de V (démarche demandée par l'étudiant, ajustements proposés par Claude Code) | Avec 108 576 lignes le filtre élimine peu ; un seuil de V écarterait toutes les paires avec `rdv` (V < 0,10) | Seuil de p à 0,05 sans correction ; ne garder que les V élevés |
| 08/12/2026 | Typologie : variables numériques transformées par rangs, même poids par variable, ACP 80 %, `chgt_dir` écarté, `exporte` oui/non ; K-means et CAH de Ward (échantillon de 10 000) ; k = 3 (proposé par Claude Code, à valider) | Insensible aux valeurs extrêmes ; manque de `chgt_dir` lié à la forme juridique ; k = 3 stable et lisible | Standardisation simple ; k = 7 (stable mais moins lisible) |
| 08/12/2026 | Typologie : K-means comme partition de référence, la CAH servant de comparaison ; k = 3 gardé (**proposé par Claude Opus, à valider par l'étudiant**, R14) | K-means est appris sur toutes les entreprises et stable (ARI 0,981) ; la CAH change avec son échantillon (ARI 0,40 à 0,74 entre échantillons) ; les conclusions sur `rdv` tiennent aux variantes de préparation | Prendre la CAH comme référence ; k = 2 (suggéré par le dendrogramme, mais trop grossier) |
| 09/12/2026 | Typologie : le rang n'est appliqué qu'aux numériques très asymétriques (|asymétrie| > 10) ; centrage-réduction seul pour les autres (**décision de l'étudiant**, seuil proposé par Claude Code, R16) | Le rang neutralise les valeurs extrêmes là où elles existent ; sur les variables symétriques il n'apporte rien | Rang sur toutes les numériques (gardé comme variante de robustesse) |
| 09/12/2026 | Notebook de typologie recentré sur le bloc du sujet : vérifications de robustesse et rééchantillonnage de la CAH retirés du notebook (**décision de l'étudiant**, R17) | Concision pour l'exposé oral ; ces tests restent documentés dans R14 et R16 | Les garder dans le notebook |
| 08/12/2026 | `ca_export_FK` : manquants imputés par tirage empirique, comme les autres variables (**décision de l'étudiant**) | Ne plus avoir de valeurs manquantes | Laisser vide avec indicatrice de manque ; imputer 0 |
| 08/12/2026 | Suppression des 55 doublons exacts ; `risque` / `evo_risque` imputés conditionnellement ; deux indicatrices de manque (**demandé par l'étudiant**, méthode proposée par Claude Code d'après la relecture) — **annulée en partie par la décision suivante** | Doublons ; combinaisons impossibles créées par le tirage ; manques liés à `rdv` | Garder les doublons ; tirage indépendant |
| 08/12/2026 | Retour au traitement du binôme pour `risque`, `evo_risque`, `type_com`, `endettement`, `chgt_dir` ; seuls ajouts gardés : imputation de `ca_export_FK`, colonne `ca_export_FK_manquant`, suppression des 55 doublons ; un classeur Excel unique rassemble données et traitements (**décision de l'étudiant**, R13) | Un jeu propre simple, fidèle au travail du binôme, sans rien inventer | Garder l'imputation conditionnelle et `evo_risque_manquant` (R12) |
| 07/12/2026 | L'analyse bivariée utilise les **données après nettoyage** (`DATA/cleaned/base_prospect_nettoyee.csv`, produit par `scripts/univarie/nettoyage_des_donnees.py`), pas le brut ; `chgt_dir` « Non renseigné » est remis en manquant pour rester binaire (demandé par l'étudiant ; la remise en manquant est proposée par Claude Code) | Les imputations (`risque`, `evo_risque`, `type_com`) et la correction d'`endettement` font partie du traitement validé en univarié | Rester sur le brut ; garder « Non renseigné » comme 3ᵉ modalité (`chgt_dir` deviendrait nominale et les 6 types de paires changeraient) |
| 07/12/2026 | Analyse bivariée organisée par type de paire (dossier `cat_x_cat/` avec `METHODE.md`, fonctions dans `scripts/outils_bivarie.py`) ; χ² + V de Cramér + résidus, Bonferroni pour les 45 paires (proposé par Claude Code, demandé par l'étudiant pour le dossier ; choix des mesures à confirmer avec le cours) | Même organisation que l'univarié, mesures de la consigne (B), V pour juger la force avec 100 000 lignes | Se fier aux seules p-valeurs |
| 07/12/2026 | Méthode propre à chaque type de paire catégorielle (Kruskal-Wallis, Cochran-Armitage, Kendall τ-b, gamma, rapport de cotes en plus du χ² et de V) (proposé par Claude Code, demandé par l'étudiant ; mesures hors consigne à confirmer avec le cours) | Le χ² et V ignorent l'ordre des variables ordinales | Utiliser le seul χ² pour toutes les paires |
| 26/11/2026 | Un notebook par variable, avec des fonctions communes et une ré-exécution automatique (proposé par Claude Code, validé par l'étudiant) | Analyses lisibles séparément, code non dupliqué, exploration relançable après nettoyage | 18 notebooks au code copié-collé |

---

## 🗓️ Historique des séances

### 26/11/2026
- Analyse univariée de `code_cr` (notebook, tableau d'effectifs, diagramme en barres), réalisée avec Claude Code (IA).
- Organisation de l'analyse univariée : un notebook par variable, [fonctions communes](scripts/univarie/outils_univarie.py) et [script de ré-exécution](scripts/univarie/executer_analyses.py), développés avec Claude Code (IA).
- Ajout du type, de la loi et de tests statistiques aux 18 variables ; correction de la conclusion sur la loi de puissance d'`effectif` (Claude Code, IA).
- Consigne : ajout, dans la partie univariée, des types de variables, des lois des variables catégorielles et des tests associés (rédigé avec Claude Code, IA).
- Réorganisation : graphiques affichés un par un dans les notebooks, suppression du dossier d'images, sujet et consignes réunis dans `sujet_et_consignes/`.
- Analyse des valeurs manquantes (notebook dédié) avec Claude Code (IA).
- Analyse univariée des 17 autres variables (notebooks 02 à 18), générée, exécutée et interprétée avec Claude Code (IA).

### 03/12/2026
- Contrôles croisés entre variables et confrontation au sujet (R5), avec Claude Code (IA).
- Ajout, dans les notebooks 05, 06, 07 et 09, d'une section listant les lignes en anomalie (Claude Code, IA).

### 07/12/2026
- Lignes en anomalie affichées dans les notebooks 02, 04, 05, 12 et 15 (R6), avec Claude Code (IA).
- Étude des valeurs répétées de `ca_total_FL` (R7), avec Claude Code (IA).
- Zoom sur la première barre du graphique en log10 de `ca_export_FK` (notebook 05) : elle ne contient que la valeur 1 (46 606 lignes), contre 1 098 pour la valeur 2 (Claude Code, IA).
- Détail de la première barre du zoom P1–P99 (0 à 329 k€, 85 993 entreprises) : 19 822 à 0, 46 606 à 1, 19 565 entre 2 et 329 ; lignes à 1 affichées avec toutes les variables (Claude Code, IA).
- Précision des montants (notebook 05) : `ca_export_FK` et `ca_total_FL` sont entiers à 100 % ; multiples de 10 : 22,59 % de l'export (surtout les zéros) et 10,10 % du CA total. Quand l'export vaut 1, le CA total reste varié (11 412 valeurs distinctes sur 46 606) (Claude Code, IA).

- Création du dossier `analyse_bivariee/cat_x_cat/` (note de méthode) et de `scripts/outils_bivarie.py` ; fonctions testées (χ² identique à `scipy`, V de `chgt_dir` et `ca_export_FK` selon la forme juridique identiques à R4) (Claude Code, IA).
- Notebook de vue d'ensemble [`00_variables_categorielles.ipynb`](notebooks/analyse_bivariee/cat_x_cat/00_variables_categorielles.ipynb) : 10 variables catégorielles par nature, résumé, modalités, 45 paires dont 9 avec `rdv` (Claude Code, IA).
- Une méthode par type de paire dans `scripts/outils_bivarie.py` (6 types : nominale × nominale, nominale × ordinale, binaire × nominale, binaire × ordinale, ordinale × ordinale, binaire × binaire) et `analyser_paire` qui choisit la méthode ; vérifications : gamma = formule 2 × 2, Z² de Cochran-Armitage = χ² à deux niveaux, Spearman identique à `scipy` (Claude Code, IA).
- Six notebooks de l'analyse bivariée catégorielle × catégorielle, un par type de paire (`01_nominale_x_nominale` à `06_binaire_x_binaire`), exécutés sans erreur : 45 paires au total, synthèse par type (`synthese_type`) et analyse détaillée de chaque paire (`analyser_paire`). Les cellules d'**interprétation restent à rédiger** (Claude Code, IA).
- `git pull` de `origin/main` (4 commits de Gautier Jourdon : scripts de nettoyage, `outputs/univarie/`, scripts rangés dans `scripts/univarie/`). Aucun fichier modifié des deux côtés, donc pas de conflit ; nos modifications locales sont conservées (merge sans commit, rien n'est encore poussé). Le déplacement des scripts cassait l'import `outils_univarie` : correction du chemin `RACINE` dans `outils_univarie.py`, `executer_analyses.py` et `generer_rapport_pdf.py` (un `.parent` de plus), ajout de `scripts/univarie` au `sys.path` des 26 notebooks et de `outils_bivarie.py`, chemins mis à jour dans `README.md` et `CLAUDE.md`. Vérification : `06_binaire_x_binaire` et `15_actionnaire` s'exécutent sans erreur (Claude Code, IA).
- Analyse bivariée basculée sur les données **après nettoyage** : `ob.charger_donnees_nettoyees()` (nouveau dans `outils_bivarie.py`) ; les 7 notebooks sont ré-exécutés sans erreur (figures : 45, 24, 24, 4, 2, 1). Manquants restants parmi les 10 variables catégorielles : `chgt_dir` seul (35 766, 32,94 %). Chiffres de la vue d'ensemble mis à jour : « Pôle urbain » 66,50 % (au lieu de 65,82 %), `evo_risque` = −3 : 156 lignes (au lieu de 154). `METHODE.md` mis à jour (Claude Code, IA).
- Conclusions rédigées dans les 6 notebooks bivariés (faits, **propositions de traitement non appliquées**, analyses à en tirer) et résumées en R8. Les 45 interprétations paire par paire sont ensuite rédigées (force, écarts les plus marqués avec effectifs observés et attendus, lecture, conditions du χ²), puis contrôlées : chacune est sous le titre de sa paire (Claude Code, IA).
- Un **rapport PDF par notebook bivarié** (`00` à `06`, 4 à 72 pages) dans `rapport/bivarie/cat_x_cat/`, généré par [`scripts/generer_rapports_bivaries.py`](scripts/generer_rapports_bivaries.py) à partir des sorties des notebooks (tableaux, résultats, 100 graphiques, interprétations, conclusions ; code masqué ; aucun fichier image créé). Les paires aux tableaux trop larges sont mises en page paysage, police réduite si besoin (minimum 4,3 px dans le rapport 01). Rendu vérifié sur le rapport 06 et sur des pages du 01 (Claude Code, IA).
- Page « Lexique et formules » ([`LEXIQUE.md`](notebooks/analyse_bivariee/cat_x_cat/LEXIQUE.md) : effectifs attendus, χ², V, résidus, Wilson, rapports, Kruskal, Spearman, τ-b, γ, Cochran-Armitage, Bonferroni, avec l'exemple `chgt_dir` × `rdv`) ajoutée en page 2 des 7 rapports bivariés (Claude Code, IA).
- Chaque tableau et graphique des rapports bivariés est expliqué : **But**, **On observe** (chiffres calculés sur la paire), **On en tire** ([`scripts/explications_bivariees.py`](scripts/explications_bivariees.py)). Vérifié : aucun bloc des 45 paires sans explication ; les phrases sont des gabarits à règles, à relire (Claude Code, IA).
- Allègement et mise en conformité avec la consigne (partie 3 : table de contingence, carte de chaleur, mesure d'association), à la demande de l'étudiant : barres empilées retirées (`01`, remplacées par une carte de chaleur dans le `02`) ; carte de chaleur **ajoutée** aux notebooks `04` et `06` qui n'en avaient pas ; fonctions inutilisées supprimées (`toutes_les_paires`, `barres_empilees`, `carte_v`). Notebooks ré-exécutés sans erreur (figures : 30, 24, 24, 8, 2, 2). Les mesures hors consigne (Kruskal-Wallis, tendance, Spearman, Kendall, gamma, rapports de taux et de cotes) sont conservées pour l'instant (Claude Code, IA).
- Section **« Guide de lecture »** ajoutée dans les 7 notebooks bivariés : but du notebook, puis pour chaque tableau, test et graphique (dans l'ordre d'affichage) son but, ce que fait la méthode et comment l'analyser ; rapports PDF régénérés (Claude Code, IA).
- Étiquette « effet » retirée du code (`outils_bivarie.py`, explications), de `METHODE.md`, du lexique, des interprétations et des conclusions ; notebooks ré-exécutés et rapports régénérés (Claude Code, IA).
- Correction du sens de l'échelle `risque` dans les textes des notebooks `02`, `04`, `05`, dont deux lectures erronées (`activite` × `risque`, `risque` × `chgt_dir`) ; rappel ajouté aux guides et aux rapports (Claude Code, IA).
- Sens d'`evo_risque` contrôlé avec le sujet et les données brutes (R9) : positif = amélioration (Claude Code, IA).
- Notebook de synthèse globale [`07_synthese_globale.ipynb`](notebooks/analyse_bivariee/cat_x_cat/07_synthese_globale.ipynb) (vue d'ensemble des 45 paires, liens avec `rdv`, une partie par type de paire, traitement proposé, limites), exécuté sans erreur, et son rapport PDF dans `rapport/bivarie/cat_x_cat/`. Il rassemble les résultats de R8, sans résultat nouveau (Claude Code, IA).
- Analyse du χ² et du V de Cramér ajoutée au notebook `07` (partie 1) : le χ² ne classe pas les paires (`dept` × `activite` : χ² = 21 325, V = 0,140 ; `forme_jur_simpl` × `actionnaire` : χ² = 17 937, V = 0,235) ; `dept` donne `code_cr` à 99,8 % mais l'inverse à 27,0 % ; lien diffus pour `dept` × `type_com`, concentré pour `forme_jur_simpl` × `actionnaire` ; 41 paires sur 45 sous V = 0,17. Les explications par filiales (SAS) et par effet mécanique (`risque` × `evo_risque`) restent des hypothèses (Claude Code, IA). Réflexion ensuite réécrite en phrases à la demande de l'étudiant. Les autres analyses du `07` (parties 2 à 5) sont aussi rédigées en un ou deux paragraphes ; le profil « structure indépendante, plutôt rurale » y est noté comme hypothèse.
- Sélection des associations ajoutée au notebook `07` : filtre χ² avec Bonferroni (43 paires significatives sur 45 ; écartées : `chgt_dir` × `rdv`, `evo_risque` × `rdv` ; 10 retenues avec conditions du χ² non respectées), classement par V, puis lecture des profils et résidus ; pas de seuil de V (Claude Code, IA ; démarche apportée par l'étudiant, ajustée).
- Test de regroupement (script temporaire, notebooks non modifiés) : modalités rares de `forme_jur_simpl` versées dans « Autres » et `evo_risque` bornée à −2. Les conditions du χ² sont alors respectées et le lien reste significatif : `forme_jur_simpl` × `actionnaire` V = 0,235 → 0,234 ; `risque` × `evo_risque` 0,229 → 0,209 ; `forme_jur_simpl` × `risque` 0,158 → 0,157. Les 7 autres paires non conformes ne sont pas retestées (Claude Code, IA).

### 08/12/2026
- Typologie des entreprises lancée à la demande de l'étudiant : `scripts/outils_clustering.py` et `notebooks/clustering/01_typologie.ipynb`, exécutés sans erreur (11 figures), résultats en R10 (Claude Code, IA).
- Relecture critique des propositions de traitement par un second modèle (Claude Opus), à la demande de l'étudiant ; notebooks et données non modifiés. Revérifié : `forme_jur_simpl` × `rdv` respecte déjà les conditions du χ² (minimum attendu 2,27 ; 2 cases sur 18 sous 5), donc pas de regroupement nécessaire pour cette paire ; les 30 lignes `evo_risque` = −4 sont toutes en classe « 1-6 » et la classe « 14 » ne descend pas sous −2. Rapporté par la relecture, non revérifié : `dept` encodé par taux de `rdv` dans les plis ferait mieux que `code_cr` (AUC 0,575 contre 0,545), mais moins bien en one-hot (≤ 0,532). Proposition à décider : garder un indicateur « `evo_risque` manquant » (`rdv` 12,55 % contre 10,30 %).
- Écart constaté entre le profil et le nettoyage : le [profil de `ca_export_FK`](outputs/univarie/résultats_analyses/ca_export_FK/profil.ipynb) recommande d'isoler les 727 erreurs métier, de travailler en ln(1 + x) et d'ajouter une indicatrice pour les 6 477 manquants ; le fichier nettoyé conserve les 6 477 manquants sans indicatrice (rien appliqué à ce jour ; à voir avec le binôme).
- Manquants de `ca_export_FK` imputés à la demande de l'étudiant, fichier nettoyé régénéré, typologie relancée (R11) (Claude Code, IA).
- Partie 4 du notebook bivarié `07` réécrite (reste à traiter) après l'imputation et la relecture. Effet de l'imputation revérifié : écart de V inférieur à 0,006 sur `risque` × `rdv`, `type_com` × `rdv`, `risque` × `evo_risque`, `evo_risque` × `rdv`, `dept` × `type_com`. Remplace les propositions de regroupement systématique de R8 (Claude Code, IA).
- Seconde relecture par Claude Opus (manquants et apport du bivarié). Revérifié : 13 lignes dans des combinaisons `risque` × `evo_risque` absentes du brut (11-13/+4 : 7 ; 8-10/−3 : 3 ; 8-10/+4 : 3), créées par le tirage ; `ca_total_FL` = 1318 sur 545 lignes (valeur suivante : 206), dont 519 sans export à l'origine (valeur par défaut probable, **hypothèse**). Rapporté, non revérifié : profils non appliqués (CA < 0 : 5 ; `evo_effectif` < −1 : 2 ; export < 0 : 205 ; export > CA : 523) et règle d'`endettement` différente de celle du profil. Données non modifiées ; la partie 4 du notebook `07` est corrigée.
- Doublons supprimés et deux corrections d'imputation appliquées au nettoyage ; 8 notebooks bivariés et la typologie relancés sans erreur (R12) (Claude Code, IA).
- À la demande de l'étudiant, retour au nettoyage du binôme avec trois ajouts seulement (doublons, `ca_export_FK`, `ca_export_FK_manquant`) ; identité avec le fichier du binôme vérifiée par le calcul ; classeur `DATA/cleaned/base_prospect_propre.xlsx` créé ; 8 notebooks bivariés et la typologie relancés sans erreur, textes corrigés, rapports PDF régénérés (R13, remplace R12) (Claude Opus, IA).
- Typologie vérifiée et complétée : chiffres du texte contrôlés et deux erreurs corrigées ; profils de la CAH caractérisés côte à côte avec K-means ; CAH refaite sur 3 autres échantillons ; robustesse testée sur 7 variantes de préparation ; analyses rédigées pour chaque tableau et graphique ; notebook exécuté sans erreur (41 cellules, 12 figures) (R14) (Claude Opus, IA).

### 09/12/2026
- Section 1 de la typologie complétée à la demande de l'étudiant : tableaux et histogrammes avant / après traitement, modalités rares, ACP avec la barre des 80 % de variance (R15) (Claude Code, IA).
- Rang limité aux variables asymétriques à la demande de l'étudiant, avant/après des variables avec et sans rang, notebook allégé, typologie relancée et textes réécrits (R16) (Claude Code, IA). Une première délégation à Claude Opus a été arrêtée avant toute modification, à la demande de l'étudiant (quota).
- Notebook de typologie recentré sur le bloc du sujet : sections de robustesse et d'échantillonnage retirées, tableaux et graphiques redondants supprimés (R17) (Claude Code, IA).

### 10/12/2026
- Notebook de typologie (tableau et carte des départements, section 6) : le filtre « 3 plus extrêmes par profil, avec au moins 200 entreprises » est remplacé, à la demande de l'étudiant, par un critère de déséquilibre : on garde **tous** les départements où un profil dépasse 50 % des entreprises, sans effectif minimum (colonne « entreprises » pour juger la fiabilité). Résultat : 11 départements sur 88 — profil 1 : 75 et 92 (50,6 % et 50,7 %) ; profil 2 : 78 (50,3 %), 67 (65,1 %), 68 (63,9 %) ; profil 3 : 12, 65, 15, 46, 9 et **48** (56,6 %, 166 entreprises, absent de l'ancien tableau à cause du seuil de 200). Le seuil de 50 % est un choix proposé par Claude (hypothèse : pas de critère donné par l'étudiant). Le texte d'analyse de la section 6 n'est pas encore revu.
- Page Notion « Typologie des entreprises », section 4 : les quatre graphiques de profils (risque, forme juridique, actionnaire, activité, avec barre « Ensemble ») sont remplacés par trois graphiques sans barre « Ensemble » : `risque` (variable brute), `exporte` et `actionnaire` ; légendes et notes de lecture réécrites (chaque profil totalise 100 %). Les images viennent des sorties du notebook (aucun fichier image ajouté au projet). Une suppression a un instant fusionné un titre avec une ligne de texte ; annulée et corrigée, page relue (Claude Code, IA).
- Notebook de typologie (section 4) : graphiques en barres des profils limités à `actionnaire` et `exporte` (variables catégorielles qui construisent le plus la composante 1 : 11,3 % et 10,4 % de l'axe) et `risque` en variable brute (et non `risque_rang`, dominante de la composante 2) ; `forme_jur_simpl` et `activite` retirées des graphiques (demande de l'étudiant) ; les catégorielles ne portent que 0,5 % de la composante 2 au total (Claude Code, IA).
- Notebook de typologie : le nuage de points K-means / CAH a été essayé sur trois plans (1-2, 1-3, 2-3), puis remis sur le seul plan des composantes 1-2 à la demande de l'étudiant ; texte d'analyse remis en conséquence (cellule à relancer) (Claude Code, IA).
- Page Notion « Application BI » : textes de la typologie raccourcis ; nouvelle partie **« Analyses bivariées »** à l'accueil avec trois sous-pages (numérique × numérique, catégorielle × numérique : « À traiter. » ; catégorielle × catégorielle : remplie). La page catégorielle reprend, pour `code_cr` × `dept`, `dept` × `type_com`, `forme_jur_simpl` × `actionnaire` et `risque` × `evo_risque`, un tableau (lignes, χ², p, V, fiabilité), un graphique, une lecture et une conclusion. Chiffres recalculés sur les données nettoyées (108 521 lignes) : V = 0,998 ; 0,298 ; 0,235 (corrigé 0,234) ; 0,229 (ρ de Spearman 0,213, τ-b 0,188, γ 0,302). Les quatre graphiques sont des images générées hors du projet (aucun fichier image dans le dépôt). **Incident :** pendant la mise en forme, le contenu de la page d'accueil a été effacé par erreur puis restauré en entier (annulations) ; titre et contenu revérifiés. **Écart non résolu :** R8 donne 14,07 % pour la classe 7 et V = 0,052 à 0,096 pour `rdv`, alors que le recalcul donne 14,03 % et `risque` × `rdv` V = 0,037 (n = 108 521 contre 108 576) : R8 date d'avant la suppression des doublons, à mettre à jour après relance des notebooks (Claude Code, IA).
- Explications à l'étudiant (K-means, inertie, silhouette, ARI, stabilité, traitement des variables catégorielles, lecture du χ² et de V) et **vidéo** [`video/Choisir_k_inertie_silhouette_ARI.mp4`](video/Choisir_k_inertie_silhouette_ARI.mp4) (6 min 29, voix de synthèse Yvette), refaite après deux erreurs : pas-à-pas de Lloyd ajouté, une seule moitié comparée à la référence (5 tirages, comme `criteres_k`), cas du point à silhouette négative sur k = 5 (Claude Code, IA).

---

## 📚 Ressources utilisées

| Date | Ressource | Usage |
|---|---|---|
| 26/11/2026 | Claude Code (Anthropic) | Code, exécution et interprétation de l'analyse de `code_cr` ; fonctions communes et script de ré-exécution ; notebooks 02 à 18 et leurs interprétations ; tests statistiques et conclusions sur les lois ; analyse des valeurs manquantes |
| 26/11/2026 | Clauset, Shalizi et Newman (2009), « Power-law distributions in empirical data », SIAM Review 51(4) | Méthode du test de loi de puissance |
| 03/12/2026 | Claude Code (Anthropic) | Contrôles croisés, confrontation au sujet et interprétation (R5) |
| 03/12/2026 | Claude Code (Anthropic) | Cellules listant les lignes en anomalie (notebooks 05, 06, 07, 09) |
| 07/12/2026 | Claude Code (Anthropic) | Cellules listant les lignes en anomalie (notebooks 02, 04, 05, 12, 15) et interprétation (R6) |
| 07/12/2026 | Claude Code (Anthropic) | Analyse des valeurs répétées de `ca_total_FL` (R7) |
| 07/12/2026 | Claude Code (Anthropic) | Histogramme zoomé de `ca_export_FK` (notebook 05) |
| 07/12/2026 | Claude Code (Anthropic) | Détail de la première barre du zoom P1–P99 de `ca_export_FK` (notebook 05) |
| 07/12/2026 | Claude Code (Anthropic) | Contrôle de la précision des montants (notebook 05) |
| 07/12/2026 | Claude Code (Anthropic) | Script de génération des rapports PDF bivariés (`generer_rapports_bivaries.py`) |
| 07/12/2026 | Claude Code (Anthropic) | Conclusions, propositions de traitement et 45 interprétations paire par paire des notebooks bivariés (R8) |
| 07/12/2026 | Claude Code (Anthropic) | Fusion avec `origin/main` et correction des chemins après le déplacement des scripts dans `scripts/univarie/` |
| 07/12/2026 | Claude Code (Anthropic) | Note de méthode catégorielle × catégorielle et `scripts/outils_bivarie.py` ; Cramér (1946), Cohen (1988) et Bergsma (2013) pour les mesures de force d'association, de mémoire, à vérifier |
| 07/12/2026 | Claude Code (Anthropic) | Notebook de vue d'ensemble des variables catégorielles et fonctions associées (`resume_variables`, `modalites_par_variable`, `types_des_paires`) |
| 07/12/2026 | Claude Code (Anthropic) | Méthodes par type de paire (Kruskal-Wallis, Cochran-Armitage, gamma de Goodman et Kruskal, Kendall τ-b), de mémoire, à vérifier avec le cours |
| 07/12/2026 | Claude Code (Anthropic) | Génération et exécution des 6 notebooks catégoriel × catégoriel et de `synthese_type` |
| 07/12/2026 | Claude Code (Anthropic) | Notebook de synthèse globale bivariée (`07_synthese_globale.ipynb`) et son rapport PDF |
| 07/12/2026 | Claude Code (Anthropic) | Réflexion sur le χ² et le V de Cramér (notebook `07`) |
| 07/12/2026 | Texte d'un autre assistant IA fourni par l'étudiant | Démarche de sélection des associations (χ² puis V), reprise avec ajustements |
| 08/12/2026 | Claude Code (Anthropic) | Module et notebook de typologie (K-means, CAH de Ward, profils), analyses rédigées (R10) ; bibliothèques scikit-learn et SciPy |
| 08/12/2026 | Claude Opus (Anthropic) | Relecture critique des propositions de traitement des données |
| 08/12/2026 | Claude Code (Anthropic) | Imputation de `ca_export_FK` dans le script de nettoyage et mise à jour de la typologie (R11) |
| 08/12/2026 | Claude Opus (Anthropic) | Seconde relecture : valeurs manquantes restantes et apport de l'analyse bivariée |
| 08/12/2026 | Claude Code (Anthropic) | Dédoublonnage, imputation conditionnelle, indicatrices de manque et mise à jour des analyses (R12) |
| 08/12/2026 | Claude Opus (Anthropic) | Retour au nettoyage du binôme avec trois ajouts, classeur Excel `base_prospect_propre.xlsx`, mise à jour des analyses (R13) |
| 08/12/2026 | Claude Opus (Anthropic) | Vérification de la typologie, caractérisation des profils de la CAH, tests de robustesse, fonctions associées dans `outils_clustering.py` et analyses rédigées (R14) |
| 09/12/2026 | Claude Code (Anthropic) | Affichage de la préparation des variables et de l'ACP dans le notebook de typologie (R15) |
| 10/12/2026 | Claude Code (Anthropic) | Explications K-means / silhouette / ARI / χ², vidéo avec voix de synthèse Yvette (edge-tts) et page Notion « Analyses bivariées » (catégorielle × catégorielle) |
