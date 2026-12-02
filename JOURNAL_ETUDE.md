# Journal de projet — Prospection d'une compagnie d'assurances

**ECUE Application Business Intelligence** (M2 IA, 2026/27) — Enseignant : Vincent Labatut

---

## 📍 Point de reprise

- **Dernière mise à jour :** 26/11/2026
- **Où on en est :** analyse univariée réalisée pour les 18 variables ; interprétations à relire.
- **Prochaine action :** relire les analyses, confirmer les définitions douteuses, puis passer à l'analyse bivariée.

---

## 📊 Tableau d'avancement

Statuts : 🟢 terminé · 🟡 en cours · ⚪ à faire

| Phase | Tâche | Statut |
|---|---|---|
| 1. Analyse | Nature et codage des variables | 🟢 (18/18) |
| | Analyse univariée | 🟢 (18/18) |
| | Analyse bivariée | ⚪ |
| 2. Nettoyage | Traitement des valeurs manquantes et erronées | ⚪ |
| | Réitération de l'exploration | ⚪ |
| 3. Rendez-vous | Taux de pénétration et cartes | ⚪ |
| 4. Typologie | Clustering et profils | ⚪ |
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

La loi de puissance suit la méthode de Clauset, Shalizi et Newman (2009), implémentée dans [`outils_univarie.py`](scripts/outils_univarie.py) (200 répétitions, version continue, x_min cherché sur une grille).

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

---

## 🧭 Décisions méthodologiques

| Date | Décision | Justification | Alternative écartée |
|---|---|---|---|
| 26/11/2026 | Un notebook par variable, avec des fonctions communes et une ré-exécution automatique (proposé par Claude Code, validé par l'étudiant) | Analyses lisibles séparément, code non dupliqué, exploration relançable après nettoyage | 18 notebooks au code copié-collé |

---

## 🗓️ Historique des séances

### 26/11/2026
- Analyse univariée de `code_cr` (notebook, tableau d'effectifs, diagramme en barres), réalisée avec Claude Code (IA).
- Organisation de l'analyse univariée : un notebook par variable, [fonctions communes](scripts/outils_univarie.py) et [script de ré-exécution](scripts/executer_analyses.py), développés avec Claude Code (IA).
- Ajout du type, de la loi et de tests statistiques aux 18 variables ; correction de la conclusion sur la loi de puissance d'`effectif` (Claude Code, IA).
- Consigne : ajout, dans la partie univariée, des types de variables, des lois des variables catégorielles et des tests associés (rédigé avec Claude Code, IA).
- Réorganisation : graphiques affichés un par un dans les notebooks, suppression du dossier d'images, sujet et consignes réunis dans `sujet_et_consignes/`.
- Analyse des valeurs manquantes (notebook dédié) avec Claude Code (IA).
- Analyse univariée des 17 autres variables (notebooks 02 à 18), générée, exécutée et interprétée avec Claude Code (IA).

---

## 📚 Ressources utilisées

| Date | Ressource | Usage |
|---|---|---|
| 26/11/2026 | Claude Code (Anthropic) | Code, exécution et interprétation de l'analyse de `code_cr` ; fonctions communes et script de ré-exécution ; notebooks 02 à 18 et leurs interprétations ; tests statistiques et conclusions sur les lois ; analyse des valeurs manquantes |
| 26/11/2026 | Clauset, Shalizi et Newman (2009), « Power-law distributions in empirical data », SIAM Review 51(4) | Méthode du test de loi de puissance |
