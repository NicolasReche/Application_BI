# Synthèse des distributions (extraite des notebooks)

- **Source** : `..\notebooks\analyse_univariee`
- **Notebooks analysés** : 18

## `code_cr` (catégorielle) — `01_code_cr.ipynb`

### Description
```text
Type pandas           : object
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 10
Modalités             : ['GALS', 'GAM', 'GCA', 'GCM', 'GGE', 'GNE', 'GOC', 'GPVL', 'GRAA', 'GSUD']
```

### Tests statistiques
**Concentration** :
```text
Modalités (k)                    : 10
Fréquence sous l'uniforme (1/k)  : 10.00 %
Modalité dominante               : GRAA (22.69 %)
Modalité la moins fréquente      : GALS (1.58 %)
Part des 3 premières             : 52.28 %
Écart à l'uniforme               : 22.8 %
Entropie normalisée (0 à 1)      : 0.923
Modalités rares (< 1 %)          : 0 []
```
**Test d'uniformité** :
```text
H0 : loi uniforme sur les modalités
χ² = 39114.6 | ddl = 9 | p-valeur = 0
Effectif théorique par modalité : 10 858 (condition ≥ 5)
Taille de l'écart, w de Cohen = 0.600 (repères usuels : 0,1 faible ; 0,3 moyen ; 0,5 fort)
Décision : H0 rejetée
```

## Conclusion : type et loi
- **Type :** catégorielle **nominale**.
- **Loi :** **loi catégorielle**, une probabilité par modalité, estimée par sa fréquence. Elle s'applique par construction : l'intérêt est dans les proportions.
- **Concentration :** GRAA domine (22,69 %), GALS est la moins fréquente (1,58 %) ; les 3 premières caisses regroupent 52,28 %. Aucune modalité sous 1 %.
- **Proximité avec l'uniforme (10 % par caisse) :** écart de 22,8 % (part des entreprises à déplacer) ; entropie normalisée 0,923.
- **Test (χ² d'ajustement à l'uniforme) :** χ² = 39 114,6, ddl = 9, p < 0,001 → **uniformité rejetée** (parmi les valeurs renseignées). w de Cohen = 0,600 : écart **fort**. Avec plus de 100 000 lignes, c'est surtout w, et non la p-valeur, qui renseigne sur l'ampleur.
- Aucune loi normale ou de puissance ne se lit sur le diagramme : l'ordre des barres est arbitraire.

## 5. Interprétation
- **10 modalités**, **aucune valeur manquante**, aucune modalité visiblement mal saisie.
- **Mode : GRAA** (24 631 entreprises, 22,7 %).
- La répartition est **déséquilibrée** : GRAA et GPVL regroupent 40,9 % des entreprises ; GRAA en compte environ 14 fois plus que GALS (1 711, 1,6 %).
- **Limite :** ces effectifs décrivent la répartition des prospects dans le fichier. Ils ne disent rien de la performance des caisses ni du taux de rendez-vous. Les causes des écarts (taille du territoire, sélection des prospects…) ne sont pas établies.
- **Nettoyage :** aucun traitement nécessaire à ce stade.
- **Suite :** `code_cr` sera exclue du clustering (consigne du sujet), puis croisée avec les profils obtenus.

---

## `dept` (catégorielle) — `02_dept.ipynb`

### Description
```text
Type pandas           : object
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 88
Modalités             : ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '21', '23', '24', '25', '26', '27', '28', '30', '31', '32', '33', '34', '36', '37', '38', '39', '40', '41', '42', '43', '45', '46', '47', '48', '50', '51', '52', '53', '54', '55', '57', '58', '59', '60', '61', '62', '63', '64', '65', '66', '67', '68', '69', '70', '71', '72', '73', '74', '75', '76', '77', '78', '79', '80', '81', '82', '83', '84', '85', '86', '87', '88', '89', '90', '91', '92', '93', '94', '95']
```

### Tests statistiques
**Concentration** :
```text
Modalités (k)                    : 88
Fréquence sous l'uniforme (1/k)  : 1.14 %
Modalité dominante               : 69 (5.92 %)
Modalité la moins fréquente      : 48 (0.15 %)
Part des 3 premières             : 15.06 %
Écart à l'uniforme               : 31.0 %
Entropie normalisée (0 à 1)      : 0.933
Modalités rares (< 1 %)          : 50 ['12', '67', '80', '60', '88', '85', '10', '39', '03', '17', '08', '27', '14', '68', '65', '18', '82', '11', '72', '43', '15', '07', '40', '24', '41', '50', '46', '19', '70', '09', '28', '79', '87', '58', '66', '52', '05', '04', '53', '32', '47', '16', '86', '61', '89', '55', '90', '36', '23', '48']
```
**Test d'uniformité** :
```text
H0 : loi uniforme sur les modalités
χ² = 83224.6 | ddl = 87 | p-valeur = 0
Effectif théorique par modalité : 1 234 (condition ≥ 5)
Taille de l'écart, w de Cohen = 0.876 (repères usuels : 0,1 faible ; 0,3 moyen ; 0,5 fort)
Décision : H0 rejetée
```

## Conclusion : type et loi
- **Type :** catégorielle **nominale**.
- **Loi :** **loi catégorielle**, une probabilité par modalité, estimée par sa fréquence. Elle s'applique par construction : l'intérêt est dans les proportions.
- **Concentration :** le département 69 domine (5,92 %), le 48 est le moins fréquent (0,15 %) ; les 3 premiers regroupent 15,06 %. **50 modalités sur 88** sont sous 1 %, ce qui est attendu quand la moyenne uniforme n'est que de 1,14 %.
- **Proximité avec l'uniforme :** écart de 31,0 % ; entropie normalisée 0,933.
- **Test (χ² d'ajustement à l'uniforme) :** χ² = 83 224,6, ddl = 87, p < 0,001 → **uniformité rejetée** (parmi les valeurs renseignées). w de Cohen = 0,876 : écart **fort**. Avec plus de 100 000 lignes, c'est surtout w, et non la p-valeur, qui renseigne sur l'ampleur.
- Aucune loi normale ou de puissance ne se lit sur le diagramme : l'ordre des barres est arbitraire.

## Interprétation
- **88 modalités**, aucune valeur manquante. **Mode : 69** (6 433 entreprises, 5,92 %).
- Répartition **très inégale** : de 6 433 (69) à 166 (48). Les départements 69, 59, 13 et 38 arrivent en tête.
- **7 numéros** entre 01 et 95 sont absents : 20, 22, 29, 35, 44, 49 et 56. Le fichier ne permet pas d'en connaître la raison.
- Les effectifs seuls ne mesurent ni la performance commerciale ni la densité d'entreprises.

**Pour le nettoyage (propositions, aucune décision prise) :** Aucune valeur manquante. Beaucoup de modalités : regroupement éventuel (par exemple par caisse) selon l'usage.

---

## `effectif` (numérique) — `03_effectif.ipynb`

### Description
```text
Type pandas           : int64
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 801
```

### Tests statistiques
**Normalité** :
```text
D'Agostino-Pearson : K² = 351071.7 | p-valeur = 0
Anderson-Darling   : A² = 26774.0 | valeur critique à 5 % = 0.787
Décision : normalité rejetée
```
**Comparaison de lois** :
```text
Valeurs testées : 108 576 (valeurs > 0 uniquement)
Loi la plus proche (plus petit D) : log-normale
```
**Loi de puissance** :
```text
x_min = 35 | α = 2.57 | queue : 30 498 valeurs (28.1 % des valeurs > 0)
D = 0.0345 | p-valeur bootstrap = 0.000 (200 répétitions, graine 0)
Décision : loi de puissance rejetée sur la queue
```

## Conclusion : type et loi
- **Normalité :** rejetée (D'Agostino-Pearson p < 0,001 ; Anderson-Darling A² = 26 774,0 > 0,787).
- **Comparaison sur les valeurs > 0 :** la **log-normale** est la plus proche (D = 0,098, contre 0,182 pour l'exponentielle et 0,404 pour la normale). **Les trois lois (normale, log-normale, exponentielle) sont rejetées** à 5 %.
- **Loi de puissance sur la queue :** **rejetée** (x_min = 35, α = 2,57, p < 0,005).
- **Conclusion :** aucune des lois testées n'est acceptée. La log-normale est la moins éloignée.
- **Limites :** avec autant de lignes, un test rejette même de petits écarts ; la distance D aide à juger la proximité. Les versions testées sont continues (approximation pour les variables entières), l'exponentielle est testée à partir de 0, et seules ces lois candidates ont été essayées.

## Interprétation
- Médiane **21**, moyenne **39,07** : la moyenne est tirée vers le haut par les grandes valeurs. La moitié centrale est comprise entre 14 et 38. Mode : 12 (6 097 entreprises). Écart-type : 135,82.
- Minimum 3, maximum 15 783 ; 99 % des entreprises ont au plus 258 employés. **11** en ont au moins 5 000.
- **Distribution :** très asymétrique à droite (asymétrie 53,94), **pas normale** (QQ-plot). Le log10 reste asymétrique (1,21) : le log-normal s'ajuste mal. Sur le graphique log-log, la queue semblait proche d'une droite, mais le **test rejette la loi de puissance** : l'impression visuelle ne suffisait pas.
- La règle 1,5 × EIQ signale 9 368 valeurs (8,6 %) : avec une longue traîne, ce ne sont **pas forcément des erreurs**.
- **Précaution de lecture :** la variable est entière ; sur le graphique en log10, les creux et certains pics viennent du découpage en classes et ne doivent pas être interprétés.

**Pour le nettoyage (propositions, aucune décision prise) :** Aucun manquant. Les grandes valeurs ne sont pas à supprimer sans raison ; envisager une transformation log avant le clustering.

---

## `ca_total_FL` (numérique) — `04_ca_total_FL.ipynb`

### Description
```text
Type pandas           : int64
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 20 879
```

### Tests statistiques
**Normalité** :
```text
D'Agostino-Pearson : K² = 359108.4 | p-valeur = 0
Anderson-Darling   : A² = 30496.0 | valeur critique à 5 % = 0.787
Décision : normalité rejetée
```
**Comparaison de lois** :
```text
Valeurs testées : 108 396 (valeurs > 0 uniquement)
Loi la plus proche (plus petit D) : log-normale
```
**Loi de puissance** :
```text
x_min = 2.594e+04 | α = 2.52 | queue : 4 693 valeurs (4.3 % des valeurs > 0)
D = 0.0161 | p-valeur bootstrap = 0.000 (200 répétitions, graine 0)
Décision : loi de puissance rejetée sur la queue
```

## Conclusion : type et loi
- **Normalité :** rejetée (D'Agostino-Pearson p < 0,001 ; Anderson-Darling A² = 30 496,0 > 0,787).
- **Comparaison sur les valeurs > 0 :** la **log-normale** est la plus proche (D = 0,057). **Les trois lois (normale, log-normale, exponentielle) sont rejetées** à 5 %.
- **Loi de puissance sur la queue :** **rejetée** (x_min = 25 940, α = 2,52, p < 0,005).
- **Conclusion :** aucune loi acceptée ; la log-normale est une **approximation** raisonnable à l'œil, pas la loi des données.
- **Limites :** avec autant de lignes, un test rejette même de petits écarts ; la distance D aide à juger la proximité. Les versions testées sont continues (approximation pour les variables entières), l'exponentielle est testée à partir de 0, et seules ces lois candidates ont été essayées.

## Interprétation
- Médiane **2 383**, moyenne **7 071,65**, écart-type 41 840,91 ; de −162 à 5 071 221. La moitié centrale est comprise entre 1 288 et 5 375.
- **Distribution :** très asymétrique à droite (57,62), **pas normale**. Le log10 des valeurs positives forme une **cloche** : allure **proche d'une loi log-normale**, mais imparfaite (asymétrie 0,53 ; aplatissement 1,51). La queue reste lourde sur le graphique log-log ; ces graphiques ne permettent pas de trancher entre les lois à longue traîne.
- **Anomalies :** 5 valeurs négatives et 175 nulles.
- **Répétitions suspectes :** la valeur **1318** apparaît **545 fois** et 791 apparaît 206 fois. Les 545 lignes à 1318 ne comptent que 12 effectifs différents, mais 543 valeurs de `ratio_benef`. *Hypothèse à vérifier :* valeurs remplacées ou reconstituées en amont ; rien ne le prouve.

**Pour le nettoyage (propositions, aucune décision prise) :** Examiner les 5 CA négatifs, les 175 CA nuls et la valeur répétée 1318 ; transformation log à envisager.

---

## `ca_export_FK` (numérique) — `05_ca_export_FK.ipynb`

### Description
```text
Type pandas           : float64
Nombre de valeurs     : 108 576
Valeurs manquantes    : 6 477 (5.97 %)
Valeurs distinctes    : 6 943
```

### Tests statistiques
**Normalité** :
```text
D'Agostino-Pearson : K² = 312474.8 | p-valeur = 0
Anderson-Darling   : A² = 32912.6 | valeur critique à 5 % = 0.787
Décision : normalité rejetée
```
**Comparaison de lois** :
```text
Valeurs testées : 82 072 (valeurs > 0 uniquement)
Loi la plus proche (plus petit D) : log-normale
```
**Loi de puissance** :
```text
x_min = 2.087e+04 | α = 2.47 | queue : 777 valeurs (0.9 % des valeurs > 0)
D = 0.0347 | p-valeur bootstrap = 0.145 (200 répétitions, graine 0)
Décision : loi de puissance non rejetée sur la queue (plausible, non prouvée)
```

## Conclusion : type et loi
- **Normalité :** rejetée (D'Agostino-Pearson p < 0,001 ; Anderson-Darling A² = 32 912,6 > 0,787).
- **Comparaison sur les valeurs > 0 :** la log-normale a le plus petit D, mais il reste très grand (0,341) à cause de la masse en 1. **Les trois lois (normale, log-normale, exponentielle) sont rejetées** à 5 %.
- **Loi de puissance sur la queue :** **non rejetée** au-delà de x_min = 20 870 (α = 2,47, p = 0,145), mais seulement pour **777 valeurs (0,9 %)** des valeurs > 0.
- **Conclusion :** aucune loi pour l'ensemble. Seule l'**extrême queue** est compatible avec une loi de puissance (plausible, non prouvée).
- **Limites :** avec autant de lignes, un test rejette même de petits écarts ; la distance D aide à juger la proximité. Les versions testées sont continues (approximation pour les variables entières), l'exponentielle est testée à partir de 0, et seules ces lois candidates ont été essayées.

## Interprétation
- 6 477 valeurs manquantes (5,97 %). Les pourcentages suivants portent sur les 102 099 valeurs présentes.
- **45,6 %** des valeurs valent exactement **1** et **19,4 %** valent **0**. Médiane 1, moyenne 865,72, maximum 811 020.
- **Distribution :** forte concentration sur 1 et 0, puis longue traîne. Ce mélange **ne suit pas une loi usuelle** (ni normale, ni log-normale).
- *Hypothèse à vérifier :* la valeur 1 pourrait être un code (absence d'export ou d'information) plutôt qu'un montant réel.
- **Anomalies :** 205 valeurs négatives ; **523** entreprises ont un export supérieur au CA total, ce qui est incohérent si les deux sont des montants comparables et positifs (à examiner, sans conclure trop vite à une erreur).
- Le libellé parle d'une « part » : les valeurs ne peuvent pas être des pourcentages. **Définition à confirmer.**

**Pour le nettoyage (propositions, aucune décision prise) :** Clarifier la valeur 1 et la définition ; traiter manquants, négatifs et export > CA total.

---

## `risque` (catégorielle) — `06_risque.ipynb`

### Description
```text
Type pandas           : object
Nombre de valeurs     : 108 576
Valeurs manquantes    : 936 (0.86 %)
Valeurs distinctes    : 5
Modalités             : ['1-6', '11-13', '14', '7', '8-10']
```

### Tests statistiques
**Concentration** :
```text
Modalités (k)                    : 5
Fréquence sous l'uniforme (1/k)  : 20.00 %
Modalité dominante               : 14 (47.22 %)
Modalité la moins fréquente      : 7 (2.04 %)
Part des 3 premières             : 95.69 %
Écart à l'uniforme               : 35.7 %
Entropie normalisée (0 à 1)      : 0.750
Modalités rares (< 1 %)          : 0 []
```
**Test d'uniformité** :
```text
H0 : loi uniforme sur les modalités
χ² = 76171.2 | ddl = 4 | p-valeur = 0
Effectif théorique par modalité : 21 528 (condition ≥ 5)
Taille de l'écart, w de Cohen = 0.841 (repères usuels : 0,1 faible ; 0,3 moyen ; 0,5 fort)
Décision : H0 rejetée
```

## Conclusion : type et loi
- **Type :** catégorielle **ordinale**.
- **Loi :** **loi catégorielle sur des modalités ordonnées**, une probabilité par modalité.
- **Fréquences cumulées** (manquants exclus) : 1-6 : 2,26 % ; 7 : 4,31 % ; 8-10 : 29,36 % ; 11-13 : 52,78 % ; 14 : 100 %.
- **Classe médiane : 11-13.**
- **Concentration :** du côté du **risque faible** (scores élevés) : la classe 14 seule représente 47,22 %.
- Les classes ont des largeurs inégales ; écart à l'uniforme 35,7 %, entropie normalisée 0,750.
- **Test (χ² d'ajustement à l'uniforme) :** χ² = 76 171,2, ddl = 4, p < 0,001 → **uniformité rejetée** (parmi les valeurs renseignées). w de Cohen = 0,841 : écart **fort**. Avec plus de 100 000 lignes, c'est surtout w, et non la p-valeur, qui renseigne sur l'ampleur.
- Ce test ne tient pas compte de l'ordre des modalités.

## Interprétation
- **Mode : 14** (50 830 entreprises, 46,82 %), soit le risque le plus faible.
- Les classes 8-10 (24,84 %) et 11-13 (23,21 %) suivent ; la classe 7 est rare (2,03 %).
- Les classes ont des **largeurs différentes** : la hauteur des barres ne se compare pas comme une densité.
- **Incohérence :** **2 435** entreprises (2,24 %) sont en classe `1-6`, alors que le sujet les suppose toutes à 7 au moins.
- 936 valeurs manquantes (0,86 %).

**Pour le nettoyage (propositions, aucune décision prise) :** Décider du sort de la classe 1-6 et des manquants ; conserver l'ordre dans le codage.

---

## `endettement` (numérique) — `07_endettement.ipynb`

### Description
```text
Type pandas           : float64
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 106 559
```

### Tests statistiques
**Normalité** :
```text
D'Agostino-Pearson : K² = 267152.8 | p-valeur = 0
Anderson-Darling   : A² = 1991.3 | valeur critique à 5 % = 0.787
Décision : normalité rejetée
```
**Comparaison de lois** :
```text
Valeurs testées : 107 623 (valeurs > 0 uniquement)
Loi la plus proche (plus petit D) : normale
```
**Loi de puissance** :
```text
x_min = 0.8838 | α = 16.07 | queue : 1 018 valeurs (0.9 % des valeurs > 0)
D = 0.0537 | p-valeur bootstrap = 0.000 (200 répétitions, graine 0)
Décision : loi de puissance rejetée sur la queue
```

## Conclusion : type et loi
- **Normalité :** rejetée (D'Agostino-Pearson p < 0,001 ; Anderson-Darling A² = 1 991,3 > 0,787).
- **Comparaison sur les valeurs > 0 :** la **normale** est la plus proche (D = 0,039). **Les trois lois (normale, log-normale, exponentielle) sont rejetées** à 5 %.
- **Loi de puissance sur la queue :** **rejetée** (x_min = 0,884, α = 16,07, p < 0,005).
- **Conclusion :** aucune loi acceptée ; sur les valeurs > 0, la normale est la moins éloignée.
- **Limites :** avec autant de lignes, un test rejette même de petits écarts ; la distance D aide à juger la proximité. Les versions testées sont continues (approximation pour les variables entières), l'exponentielle est testée à partir de 0, et seules ces lois candidates ont été essayées.

## Interprétation
- Médiane **0,3654**, moyenne 0,3783 ; la moitié centrale est comprise entre 0,2434 et 0,5030. Écart-type 0,2536.
- **Distribution :** au centre (entre P1 et P99), une seule bosse, un peu asymétrique à droite, proche **visuellement** d'une cloche. Sur l'ensemble, elle n'est **pas normale** à cause d'une queue extrême à gauche (minimum −20,12 ; asymétrie −25,70). Le log-normal s'ajuste mal.
- **939** ratios négatifs, dont 65 sous −1 : avec la définition donnée, cela correspondrait à des **capitaux propres négatifs**, ce qui peut exister.
- **152** ratios dépassent 1 : des capitaux propres supérieurs au total du bilan sont **anormaux** avec la définition comptable usuelle. La définition est à vérifier.
- Le nom est trompeur : plus le ratio est élevé, plus la part des capitaux propres est grande.

**Pour le nettoyage (propositions, aucune décision prise) :** Examiner les ratios supérieurs à 1 et les valeurs très négatives.

---

## `evo_benefice` (numérique) — `08_evo_benefice.ipynb`

### Description
```text
Type pandas           : float64
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 96 037
```

### Tests statistiques
**Normalité** :
```text
D'Agostino-Pearson : K² = 356170.9 | p-valeur = 0
Anderson-Darling   : A² = 33933.0 | valeur critique à 5 % = 0.787
Décision : normalité rejetée
```
**Comparaison de lois** :
```text
Valeurs testées : 68 929 (valeurs > 0 uniquement)
Loi la plus proche (plus petit D) : log-normale
```
**Loi de puissance** :
```text
x_min = 3.258 | α = 2.01 | queue : 9 980 valeurs (14.5 % des valeurs > 0)
D = 0.0249 | p-valeur bootstrap = 0.000 (200 répétitions, graine 0)
Décision : loi de puissance rejetée sur la queue
```

## Conclusion : type et loi
- **Normalité :** rejetée (D'Agostino-Pearson p < 0,001 ; Anderson-Darling A² = 33 933,0 > 0,787).
- **Comparaison sur les valeurs > 0 :** la **log-normale** est la plus proche (D = 0,099), sur les seules valeurs > 0 : les négatives et les nulles sont ignorées. **Les trois lois (normale, log-normale, exponentielle) sont rejetées** à 5 %.
- **Loi de puissance sur la queue :** **rejetée** (x_min = 3,26, α = 2,01, p < 0,005).
- **Conclusion :** aucune des lois testées n'est acceptée.
- **Limites :** avec autant de lignes, un test rejette même de petits écarts ; la distance D aide à juger la proximité. Les versions testées sont continues (approximation pour les variables entières), l'exponentielle est testée à partir de 0, et seules ces lois candidates ont été essayées.

## Interprétation
- Médiane **0,1628**, moyenne **1,4810**, écart-type 26,58 : la moyenne et l'écart-type sont très sensibles aux extrêmes. La moitié centrale est comprise entre −0,2665 et 0,9217.
- De −1 763,74 à 3 334,32 ; 38 792 valeurs négatives, 855 nulles ; **3 987** valeurs dépassent 10 en valeur absolue.
- **Distribution :** pic central étroit et **queues lourdes des deux côtés**, **pas normale**. Le log10 ne montre que les valeurs positives (36,5 % des lignes en sont exclues) et ne forme pas une cloche régulière.
- **Pic inattendu :** **11 217** valeurs entre 0,14 et 0,19, autour de la médiane, sans valeur unique dominante (la plus fréquente n'apparaît que 32 fois). *Origine inconnue :* à investiguer.

**Pour le nettoyage (propositions, aucune décision prise) :** Investiguer le pic entre 0,14 et 0,19 et les taux extrêmes ; vérifier la formule.

---

## `ratio_benef` (numérique) — `09_ratio_benef.ipynb`

### Description
```text
Type pandas           : float64
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 106 011
```

### Tests statistiques
**Normalité** :
```text
D'Agostino-Pearson : K² = 493802.1 | p-valeur = 0
Anderson-Darling   : A² = 40544.5 | valeur critique à 5 % = 0.787
Décision : normalité rejetée
```
**Comparaison de lois** :
```text
Valeurs testées : 99 814 (valeurs > 0 uniquement)
Loi la plus proche (plus petit D) : log-normale
```
**Loi de puissance** :
```text
x_min = 9.555 | α = 3.25 | queue : 11 919 valeurs (11.9 % des valeurs > 0)
D = 0.0278 | p-valeur bootstrap = 0.000 (200 répétitions, graine 0)
Décision : loi de puissance rejetée sur la queue
```

## Conclusion : type et loi
- **Normalité :** rejetée (D'Agostino-Pearson p < 0,001 ; Anderson-Darling A² = 40 544,5 > 0,787).
- **Comparaison sur les valeurs > 0 :** la **log-normale** est la plus proche (D = 0,093), sur les seules valeurs > 0. **Les trois lois (normale, log-normale, exponentielle) sont rejetées** à 5 %.
- **Loi de puissance sur la queue :** **rejetée** (x_min = 9,56, α = 3,25, p < 0,005).
- **Conclusion :** aucune des lois testées n'est acceptée.
- **Limites :** avec autant de lignes, un test rejette même de petits écarts ; la distance D aide à juger la proximité. Les versions testées sont continues (approximation pour les variables entières), l'exponentielle est testée à partir de 0, et seules ces lois candidates ont été essayées.

## Interprétation
- Médiane **3,11**, moyenne 5,99, écart-type 363,90 ; de −13 015,05 à 68 999,58. La moitié centrale est comprise entre 1,31 et 5,73 ; 8 189 valeurs négatives et 573 nulles.
- **Distribution :** pic étroit, **saut net autour de 0** (beaucoup moins de valeurs juste en dessous qu'au-dessus) et queues très lourdes (asymétrie 156,01) : **pas normale**, et aucune loi usuelle ne ressort de ces graphiques.
- **196** ratios dépassent 100 en valeur absolue (bénéfice ou perte supérieur au CA) : rare, à examiner.
- **Incohérence :** les **175** lignes à CA nul ont un ratio compris entre **2,03 et 4,51**, alors que la formule 100 × bénéfice / CA est indéfinie. *Hypothèse :* l'une des deux variables a été arrondie ou remplacée ; à vérifier.

**Pour le nettoyage (propositions, aucune décision prise) :** Examiner le lien avec les CA nuls et les ratios extrêmes.

---

## `evo_effectif` (numérique) — `10_evo_effectif.ipynb`

### Description
```text
Type pandas           : float64
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 55 485
```

### Tests statistiques
**Normalité** :
```text
D'Agostino-Pearson : K² = 414820.7 | p-valeur = 0
Anderson-Darling   : A² = 29170.8 | valeur critique à 5 % = 0.787
Décision : normalité rejetée
```
**Comparaison de lois** :
```text
Valeurs testées :
50 470 (valeurs > 0 uniquement)
Loi la plus proche (plus petit D) : log-normale
```
**Loi de puissance** :
```text
x_min = 1.634 | α = 2.45 | queue : 2 185 valeurs (4.3 % des valeurs > 0)
D = 0.0183 | p-valeur bootstrap = 0.085 (200 répétitions, graine 0)
Décision : loi de puissance rejetée sur la queue
```

## Conclusion : type et loi
- **Normalité :** rejetée (D'Agostino-Pearson p < 0,001 ; Anderson-Darling A² = 29 170,8 > 0,787).
- **Comparaison sur les valeurs > 0 :** la **log-normale** est la plus proche (D = 0,064), sur les seules valeurs > 0. **Les trois lois (normale, log-normale, exponentielle) sont rejetées** à 5 %.
- **Loi de puissance sur la queue :** **rejetée de peu** (x_min = 1,63, α = 2,45, p = 0,085 pour un seuil de 0,10) : avec 200 répétitions, ce résultat est **limite**.
- **Conclusion :** aucune loi acceptée ; la log-normale est la moins éloignée pour les valeurs > 0.
- **Limites :** avec autant de lignes, un test rejette même de petits écarts ; la distance D aide à juger la proximité. Les versions testées sont continues (approximation pour les variables entières), l'exponentielle est testée à partir de 0, et seules ces lois candidates ont été essayées.

## Interprétation
- Médiane **0**, moyenne 0,1856, écart-type 1,89 ; la moitié centrale est comprise entre 0 et 0,1753.
- **31 475** taux nuls (29,0 %) et 26 631 négatifs ; maximum 239,6.
- **Distribution :** **pic en 0** et longue traîne à droite, **pas normale**. La seule partie positive, représentée en log10, a une allure en cloche (asymétrie 0,47 ; aplatissement 1,01) : **à peu près log-normale pour les valeurs > 0 uniquement**.
- **Anomalie :** 2 valeurs sous −1 (−1,006 et −1,062) : impossible pour une baisse relative d'effectif, si le codage est bien une proportion.

**Pour le nettoyage (propositions, aucune décision prise) :** Traiter les 2 valeurs sous −1 ; examiner les très fortes hausses.

---

## `evo_risque` (catégorielle) — `11_evo_risque.ipynb`

### Description
```text
Type pandas           : object
Nombre de valeurs     : 108 576
Valeurs manquantes    : 1 538 (1.42 %)
Valeurs distinctes    : 9
Modalités             : ['-1', '-2', '-3', '-4', '0', '1', '2', '3', '4']
```

### Tests statistiques
**Concentration** :
```text
Modalités (k)                    : 9
Fréquence sous l'uniforme (1/k)  : 11.11 %
Modalité dominante               : 0 (66.53 %)
Modalité la moins fréquente      : -4 (0.03 %)
Part des 3 premières             : 87.21 %
Écart à l'uniforme               : 55.6 %
Entropie normalisée (0 à 1)      : 0.529
Modalités rares (< 1 %)          : 3 ['4', '-3', '-4']
```
**Test d'uniformité** :
```text
H0 : loi uniforme sur les modalités
χ² = 345357.6 | ddl = 8 | p-valeur = 0
Effectif théorique par modalité : 11 893 (condition ≥ 5)
Taille de l'écart, w de Cohen = 1.796 (repères usuels : 0,1 faible ; 0,3 moyen ; 0,5 fort)
Décision : H0 rejetée
```

## Conclusion : type et loi
- **Type :** catégorielle **ordinale**.
- **Loi :** **loi catégorielle sur des modalités ordonnées**, une probabilité par modalité.
- **Fréquences cumulées** (manquants exclus) : −4 : 0,03 % ; −3 : 0,17 % ; −2 : 4,23 % ; −1 : 13,64 % ; 0 : 80,18 % ; 1 : 91,45 % ; 2 : 97,14 % ; 3 : 99,25 % ; 4 : 100 %.
- **Classe médiane : 0.**
- **Concentration :** forte sur 0 (66,53 %). Le côté positif (19,82 %) est plus chargé que le négatif (13,64 %).
- Modalités sous 1 % : 4, −3 et −4. Écart à l'uniforme 55,6 %, entropie normalisée 0,529.
- **Test (χ² d'ajustement à l'uniforme) :** χ² = 345 357,6, ddl = 8, p < 0,001 → **uniformité rejetée** (parmi les valeurs renseignées). w de Cohen = 1,796 : écart **très fort**. Avec plus de 100 000 lignes, c'est surtout w, et non la p-valeur, qui renseigne sur l'ampleur.
- Ce test ne tient pas compte de l'ordre des modalités.

## Interprétation
- **Mode : 0** (71 215 entreprises, 65,59 %).
- Les valeurs positives (21 218) sont plus nombreuses que les négatives (14 605). Le sens du signe n'étant pas précisé, on ne peut pas parler d'amélioration ou de dégradation.
- La répartition est **concentrée sur 0** et asymétrique : les valeurs −3 et −4 sont très rares (154 et 30), contre 2 255 et 804 pour 3 et 4.
- 1 538 valeurs manquantes (1,42 %).

**Pour le nettoyage (propositions, aucune décision prise) :** Traiter les manquants ; confirmer la définition et le sens du signe.

---

## `age` (numérique) — `12_age.ipynb`

### Description
```text
Type pandas           : int64
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 101
```

### Tests statistiques
**Normalité** :
```text
D'Agostino-Pearson : K² = 10095.8 | p-valeur = 0
Anderson-Darling   : A² = 1959.8 | valeur critique à 5 % = 0.787
Décision : normalité rejetée
```
**Comparaison de lois** :
```text
Valeurs testées : 108 576 (valeurs > 0 uniquement)
Loi la plus proche (plus petit D) : log-normale
```
**Loi de puissance** :
```text
x_min = 67 | α = 7.67 | queue : 111 valeurs (0.1 % des valeurs > 0)
D = 0.1081 | p-valeur bootstrap = 0.465 (200 répétitions, graine 0)
Décision : loi de puissance non rejetée sur la queue (plausible, non prouvée)
```

## Conclusion : type et loi
- **Normalité :** rejetée (D'Agostino-Pearson p < 0,001 ; Anderson-Darling A² = 1 959,8 > 0,787).
- **Comparaison sur les valeurs > 0 :** la **log-normale** est la plus proche (D = 0,059). **Les trois lois (normale, log-normale, exponentielle) sont rejetées** à 5 %.
- **Loi de puissance sur la queue :** **non rejetée** au-delà de x_min = 67 (α = 7,67, p = 0,465), mais pour **111 valeurs seulement (0,1 %)** : ce résultat ne renseigne presque pas sur la variable.
- **Conclusion :** aucune loi acceptée pour l'ensemble ; la log-normale est la moins éloignée.
- **Limites :** avec autant de lignes, un test rejette même de petits écarts ; la distance D aide à juger la proximité. Les versions testées sont continues (approximation pour les variables entières), l'exponentielle est testée à partir de 0, et seules ces lois candidates ont été essayées.

## Interprétation
- Médiane **20**, moyenne **22,64**, écart-type 13,21 ; la moitié centrale est comprise entre 13 et 30. Mode : 18 (4 046).
- De 1 à 124 ; 99 % des entreprises ont au plus 57 ; **7** ont au moins 100.
- **Distribution :** une bosse principale, **asymétrie modérée à droite** (0,84). Le QQ-plot s'écarte nettement de la droite aux extrémités : **pas normale**. Le log-normal ne convient pas bien non plus, et rien n'évoque une loi de puissance.
- Un âge de plus de 100 ans est possible pour une entreprise : **pas forcément une erreur**.
- De **petites bosses** apparaissent vers 44 et 51, visibles avec une classe par âge : leur origine est inconnue.
- **Précaution de lecture :** la variable est entière ; sur le graphique en log10, les creux et certains pics viennent du découpage en classes et ne doivent pas être interprétés.

**Pour le nettoyage (propositions, aucune décision prise) :** Aucun manquant ; aucun traitement évident.

---

## `type_com` (catégorielle) — `13_type_com.ipynb`

### Description
```text
Type pandas           : object
Nombre de valeurs     : 108 576
Valeurs manquantes    : 1 079 (0.99 %)
Valeurs distinctes    : 4
Modalités             : ['Commune monopolarisée', 'Commune multipolarisée', 'Espace à dominante rurale', 'Pôle urbain']
```

### Tests statistiques
**Concentration** :
```text
Modalités (k)                    : 4
Fréquence sous l'uniforme (1/k)  : 25.00 %
Modalité dominante               : Pôle urbain (66.48 %)
Modalité la moins fréquente      : Commune multipolarisée (4.73 %)
Part des 3 premières             : 95.27 %
Écart à l'uniforme               : 41.5 %
Entropie normalisée (0 à 1)      : 0.697
Modalités rares (< 1 %)          : 0 []
```
**Test d'uniformité** :
```text
H0 : loi uniforme sur les modalités
χ² = 102192.6 | ddl = 3 | p-valeur = 0
Effectif théorique par modalité : 26 874 (condition ≥ 5)
Taille de l'écart, w de Cohen = 0.975 (repères usuels : 0,1 faible ; 0,3 moyen ; 0,5 fort)
Décision : H0 rejetée
```

## Conclusion : type et loi
- **Type :** catégorielle **nominale**.
- **Loi :** **loi catégorielle**, une probabilité par modalité, estimée par sa fréquence. Elle s'applique par construction : l'intérêt est dans les proportions.
- **Concentration :** Pôle urbain domine (66,48 % des valeurs renseignées) ; la commune multipolarisée est la moins fréquente (4,73 %). Aucune modalité sous 1 %.
- **Proximité avec l'uniforme (25 %) :** écart de 41,5 % ; entropie normalisée 0,697.
- **Test (χ² d'ajustement à l'uniforme) :** χ² = 102 192,6, ddl = 3, p < 0,001 → **uniformité rejetée** (parmi les valeurs renseignées). w de Cohen = 0,975 : écart **fort**. Avec plus de 100 000 lignes, c'est surtout w, et non la p-valeur, qui renseigne sur l'ampleur.
- Aucune loi normale ou de puissance ne se lit sur le diagramme : l'ordre des barres est arbitraire.

## Interprétation
- **Mode : Pôle urbain** (71 465, 65,82 %).
- Puis espace à dominante rurale (17,40 %), commune monopolarisée (11,11 %) et multipolarisée (4,68 %).
- 1 079 valeurs manquantes (0,99 %). Répartition déséquilibrée.

**Pour le nettoyage (propositions, aucune décision prise) :** Traiter les manquants (catégorie « inconnu » ou autre méthode).

---

## `activite` (catégorielle) — `14_activite.ipynb`

### Description
```text
Type pandas           : object
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 11
Modalités             : ['Commerce Autres', 'Commerce de gros et intermédiaires du commerce', 'Construction : Autres', 'Construction : Travaux divers. Menuiserie. Miroiterie', 'Hotels et restaurants', 'Industrie alimentaire. bois.cuir', 'Industrie manufacturière : Autres', 'Industrie manufacturière : Métallurgie. travail des métaux', 'Santé et action sociale. services sociaux. éducation. autres', 'Services. Location. Immobilier', 'Transport']
```

### Tests statistiques
**Concentration** :
```text
Modalités (k)                    : 11
Fréquence sous l'uniforme (1/k)  : 9.09 %
Modalité dominante               : Commerce Autres (14.13 %)
Modalité la moins fréquente      : Construction : Autres (4.00 %)
Part des 3 premières             : 40.86 %
Écart à l'uniforme               : 20.3 %
Entropie normalisée (0 à 1)      : 0.962
Modalités rares (< 1 %)          : 0 []
```
**Test d'uniformité** :
```text
H0 : loi uniforme sur les modalités
χ² = 19363.6 | ddl = 10 | p-valeur = 0
Effectif théorique par modalité : 9 871 (condition ≥ 5)
Taille de l'écart, w de Cohen = 0.422 (repères usuels : 0,1 faible ; 0,3 moyen ; 0,5 fort)
Décision : H0 rejetée
```

## Conclusion : type et loi
- **Type :** catégorielle **nominale**.
- **Loi :** **loi catégorielle**, une probabilité par modalité, estimée par sa fréquence. Elle s'applique par construction : l'intérêt est dans les proportions.
- **Concentration :** faible. Dominante : Commerce Autres (14,13 %) ; moins fréquente : Construction : Autres (4,00 %) ; les 3 premières font 40,86 %. Aucune modalité sous 1 %.
- **Proximité avec l'uniforme (9,09 %) :** écart de 20,3 % ; entropie normalisée 0,962. C'est la répartition la plus proche de l'uniforme parmi les variables nominales étudiées.
- **Test (χ² d'ajustement à l'uniforme) :** χ² = 19 363,6, ddl = 10, p < 0,001 → **uniformité rejetée** (parmi les valeurs renseignées). w de Cohen = 0,422 : écart **entre moyen et fort**. Avec plus de 100 000 lignes, c'est surtout w, et non la p-valeur, qui renseigne sur l'ampleur.
- Aucune loi normale ou de puissance ne se lit sur le diagramme : l'ordre des barres est arbitraire.

## Interprétation
- **11 modalités**, aucune valeur manquante. **Mode : Commerce Autres** (14,13 %).
- Cinq secteurs dépassent chacun 11 % ; le moins représenté est « Construction : Autres » (4,00 %). La répartition est **moins déséquilibrée** que celle de plusieurs autres variables catégorielles.
- Plusieurs intitulés contiennent « Autres », des catégories potentiellement hétérogènes.

**Pour le nettoyage (propositions, aucune décision prise) :** Aucun traitement nécessaire à ce stade.

---

## `actionnaire` (catégorielle) — `15_actionnaire.ipynb`

### Description
```text
Type pandas           : object
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 4
Modalités             : ['entreprise', 'famille', "pas d'actionnaire", 'personne physique']
```

### Tests statistiques
**Concentration** :
```text
Modalités (k)                    :
4
Fréquence sous l'uniforme (1/k)  : 25.00 %
Modalité dominante               : pas d'actionnaire (53.65 %)
Modalité la moins fréquente      : famille (3.25 %)
Part des 3 premières             : 96.75 %
Écart à l'uniforme               : 35.9 %
Entropie normalisée (0 à 1)      : 0.758
Modalités rares (< 1 %)          : 0 []
```
**Test d'uniformité** :
```text
H0 : loi uniforme sur les modalités
χ² = 67219.5 | ddl = 3 | p-valeur = 0
Effectif théorique par modalité : 27 144 (condition ≥ 5)
Taille de l'écart, w de Cohen = 0.787 (repères usuels : 0,1 faible ; 0,3 moyen ; 0,5 fort)
Décision : H0 rejetée
```

## Conclusion : type et loi
- **Type :** catégorielle **nominale**.
- **Loi :** **loi catégorielle**, une probabilité par modalité, estimée par sa fréquence. Elle s'applique par construction : l'intérêt est dans les proportions.
- **Concentration :** « pas d'actionnaire » domine (53,65 %), « famille » est la moins fréquente (3,25 %). Aucune modalité sous 1 %.
- **Proximité avec l'uniforme (25 %) :** écart de 35,9 % ; entropie normalisée 0,758.
- **Test (χ² d'ajustement à l'uniforme) :** χ² = 67 219,5, ddl = 3, p < 0,001 → **uniformité rejetée** (parmi les valeurs renseignées). w de Cohen = 0,787 : écart **fort**. Avec plus de 100 000 lignes, c'est surtout w, et non la p-valeur, qui renseigne sur l'ampleur.
- Aucune loi normale ou de puissance ne se lit sur le diagramme : l'ordre des barres est arbitraire.

## Interprétation
- **4 modalités**, aucune valeur manquante. **Mode : « pas d'actionnaire »** (53,65 %).
- Puis entreprise (32,28 %), personne physique (10,83 %) et famille (3,25 %).
- La définition de « pas d'actionnaire » n'est pas donnée : *à vérifier* qu'elle ne désigne pas une information inconnue.

**Pour le nettoyage (propositions, aucune décision prise) :** Confirmer le sens de « pas d'actionnaire ».

---

## `forme_jur_simpl` (catégorielle) — `16_forme_jur_simpl.ipynb`

### Description
```text
Type pandas           : object
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 9
Modalités             : ['Affaire personnelle', 'Autres', 'Coop. Ou union agricole', 'Forme juridique agricole', 'SARL', 'Societe anonyme', 'Société civile', 'Société en nom collectif', 'Société par actions simplifiée']
```

### Tests statistiques
**Concentration** :
```text
Modalités (k)                    : 9
Fréquence sous l'uniforme (1/k)  : 11.11 %
Modalité dominante               : SARL (44.27 %)
Modalité la moins fréquente      : Société civile (0.02 %)
Part des 3 premières             : 92.70 %
Écart à l'uniforme               : 59.4 %
Entropie normalisée (0 à 1)      : 0.585
Modalités rares (< 1 %)          : 3 ['Coop. Ou union agricole', 'Forme juridique agricole', 'Société civile']
```
**Test d'uniformité** :
```text
H0 : loi uniforme sur les modalités
χ² = 214688.4 | ddl = 8 | p-valeur = 0
Effectif théorique par modalité : 12 064 (condition ≥ 5)
Taille de l'écart, w de Cohen = 1.406 (repères usuels : 0,1 faible ; 0,3 moyen ; 0,5 fort)
Décision : H0 rejetée
```

## Conclusion : type et loi
- **Type :** catégorielle **nominale**.
- **Loi :** **loi catégorielle**, une probabilité par modalité, estimée par sa fréquence. Elle s'applique par construction : l'intérêt est dans les proportions.
- **Concentration :** forte. SARL domine (44,27 %) et les 3 premières formes regroupent 92,70 %. Modalités sous 1 % : coopérative ou union agricole, forme juridique agricole, société civile (0,02 %).
- **Proximité avec l'uniforme (11,11 %) :** écart de 59,4 % ; entropie normalisée 0,585.
- **Test (χ² d'ajustement à l'uniforme) :** χ² = 214 688,4, ddl = 8, p < 0,001 → **uniformité rejetée** (parmi les valeurs renseignées). w de Cohen = 1,406 : écart **très fort**. Avec plus de 100 000 lignes, c'est surtout w, et non la p-valeur, qui renseigne sur l'ampleur.
- Aucune loi normale ou de puissance ne se lit sur le diagramme : l'ordre des barres est arbitraire.

## Interprétation
- **9 modalités**, aucune valeur manquante. **Mode : SARL** (44,27 %).
- SARL, société par actions simplifiée et société anonyme représentent **92,7 %** des entreprises.
- Trois modalités sont **très rares** : coopérative ou union agricole (94), forme juridique agricole (24) et société civile (22).
- « Societe anonyme » est écrit sans accents, contrairement à d'autres libellés : sans effet sur les effectifs.

**Pour le nettoyage (propositions, aucune décision prise) :** Envisager de regrouper les modalités rares ; harmoniser les libellés.

---

## `chgt_dir` (catégorielle) — `17_chgt_dir.ipynb`

### Description
```text
Type pandas           : object
Nombre de valeurs     : 108 576
Valeurs manquantes    : 35 766 (32.94 %)
Valeurs distinctes    : 2
Modalités             : ['0', '1']
```

## Conclusion : type et loi
- **Type :** catégorielle **binaire**.
- **Loi :** **Bernoulli(p)** pour la valeur d'une entreprise.
- **Proportion de 1 :** p ≈ **0,176 parmi les 72 810 valeurs renseignées** (35 766 manquantes). On ignore si p serait le même pour les valeurs manquantes.
- **Déséquilibre :** environ 4,67 « 0 » pour un « 1 ».
- **Test binomial de H0 : p = 0,5 :** p observé = 0,1764, IC à 95 % [0,1736 ; 0,1792], p-valeur < 0,001 → **équilibre rejeté**.
- Ce test porte sur la valeur de p, **pas sur la loi de Bernoulli** : toute variable à deux valeurs 0/1 suit une Bernoulli, et les seules proportions ne permettent pas de la mettre en défaut. Le test et l'intervalle supposent des entreprises indépendantes.

## Interprétation
- **Mode : 0** (59 967, 55,23 % de toutes les lignes) ; 1 : 12 843 (11,83 %).
- **35 766 valeurs manquantes (32,94 %)** : le principal problème de la variable.
- Parmi les 72 810 valeurs renseignées, 17,6 % signalent un changement.
- Remplacer tous les manquants par le mode ferait passer la part des « 0 » d'environ 82,4 % (valeurs renseignées) à environ 88,2 % (toutes les lignes), en inventant 35 766 réponses.

**Pour le nettoyage (propositions, aucune décision prise) :** Ne pas supprimer un tiers des lignes sans analyse ; tester le lien entre absence et autres variables ; envisager une modalité « inconnu ».

---

## `rdv` (catégorielle) — `18_rdv.ipynb`

### Description
```text
Type pandas           : object
Nombre de valeurs     : 108 576
Valeurs manquantes    : 0 (0.00 %)
Valeurs distinctes    : 2
Modalités             : ['0', '1']
```

## Conclusion : type et loi
- **Type :** catégorielle **binaire**.
- **Loi :** **Bernoulli(p)** pour la valeur d'une entreprise.
- **Proportion de 1 :** p ≈ **0,103** (aucune valeur manquante).
- **Déséquilibre :** fort, environ 8,68 « 0 » pour un « 1 ».
- **Test binomial de H0 : p = 0,5 :** p observé = 0,1033, IC à 95 % [0,1015 ; 0,1051], p-valeur < 0,001 → **équilibre rejeté**.
- Ce test porte sur la valeur de p, **pas sur la loi de Bernoulli** : toute variable à deux valeurs 0/1 suit une Bernoulli, et les seules proportions ne permettent pas de la mettre en défaut. Le test et l'intervalle supposent des entreprises indépendantes.

## Interprétation
- **Mode : 0**. **11 213** rendez-vous acceptés (**10,33 %**) contre 97 363 refus ou non-prises (89,67 %). Aucune valeur manquante.
- **Classes très déséquilibrées :** prédire toujours 0 donnerait environ 89,7 % d'exactitude sans trouver aucun rendez-vous ; il faudra aussi regarder précision, rappel et F1.
- `rdv` est le résultat de la campagne : à **exclure du clustering**.

**Pour le nettoyage (propositions, aucune décision prise) :** Aucun nettoyage ; tenir compte du déséquilibre pour la prédiction.

---
