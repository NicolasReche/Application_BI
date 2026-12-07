# Analyse bivariée — catégorielle × catégorielle : méthode

*Aide : document rédigé avec Claude Code (IA), 07/12/2026. Les points marqués **(à confirmer)** sont des propositions de méthode à valider avec le cours ou l'enseignant.*

Outils : [`scripts/outils_bivarie.py`](../../../scripts/outils_bivarie.py) (calculs et graphiques communs). L'interprétation reste dans chaque notebook, comme pour l'analyse univariée.

---

## 1. Ce que demandent le sujet et la consigne

Pour **chaque paire** de variables de la table, le sujet demande :

1. un **graphique** adapté aux natures des deux variables, **discuté** ;
2. une (ou plusieurs) **mesure d'association**, discutée en la **confrontant au graphique** ;
3. dire si la valeur est **statistiquement significative** ;
4. s'attarder sur les paires **fortement associées** et sur les associations (ou absences d'association) **inattendues** ;
5. utiliser ces résultats pour **détecter d'autres problèmes** (par exemple des variables redondantes).

Pour catégorielle × catégorielle, la consigne indique : **table de contingence, matrice en couleurs / carte de chaleur, mesure d'association**.

---

## 2. Quelles paires étudier

Les **10 variables catégorielles** donnent **45 paires** (10 × 9 / 2).

| Groupe | Variables |
|---|---|
| Nominales (6) | `code_cr`, `dept`, `type_com`, `activite`, `actionnaire`, `forme_jur_simpl` |
| Ordinales (2) | `risque`, `evo_risque` |
| Binaires (2) | `chgt_dir`, `rdv` |

- **Les 9 paires avec `rdv`** sont les plus importantes pour le projet : `rdv` est le résultat de la campagne (voir [le sujet](../../../sujet_et_consignes/sujet_assurances.pdf), partie 4).
- **Toutes les autres** servent à comprendre les données et à repérer des redondances.
- Les paires numérique × numérique et catégorielle × numérique ont leurs propres dossiers (à venir).

---

## 3. Démarche pour une paire (x, y)

Dans l'ordre :

| # | Étape | Fonction | Ce qu'on regarde |
|---|---|---|---|
| 1 | **Table de contingence** | `table_contingence` | Les effectifs de chaque combinaison ; les cases vides ou minuscules |
| 2 | **Profils en pourcentage** | `profils` (`sens="lignes"`) | La répartition de y **dans** chaque modalité de x. Si les lignes se ressemblent, il n'y a pas d'association |
| 3 | **Graphique** | `carte_chaleur`, `barres_empilees` | La forme de la dépendance ; à confronter à la mesure |
| 4 | **Test du χ² d'indépendance** | `test_chi2` | La **significativité** (p-valeur) et la **validité du test** (conditions) |
| 5 | **V de Cramér** | `test_chi2` (affiché) | La **force** de l'association, de 0 à 1 |
| 6 | **Résidus standardisés** | `residus_standardises`, `carte_chaleur(mode="residus")` | **Où** se situe l'écart : quelles combinaisons sont plus ou moins fréquentes que prévu |
| 7 | **Interprétation** | – | Sens, force, limites, lien avec les problèmes repérés en univarié |

La fonction `analyser_paire(x, y)` enchaîne ces étapes avec **la méthode adaptée au type de paire** (voir 4.7) ; `analyser(x, y)` applique la version générale (nominale × nominale).

---

## 4. Les méthodes

### 4.1 Table de contingence
Tableau croisé des effectifs. Lignes = modalités de x, colonnes = modalités de y. Les **totaux** donnent les distributions univariées.

### 4.2 Profils (pourcentages par ligne)
Chaque ligne est ramenée à 100 %. Pour `rdv`, c'est le **taux de rendez-vous** de chaque modalité (le « taux de pénétration » du sujet). Choisir le sens selon la question :
- **par ligne** : « parmi les entreprises de type x, quelle part a la modalité y ? » (cas usuel, x = explicatif, y = `rdv`) ;
- **par colonne** : « parmi les entreprises de y, quelle est la composition en x ? ».

### 4.3 Test du χ² d'indépendance
- **H0 :** x et y sont indépendantes (le profil de y ne dépend pas de x).
- **Statistique :** χ² = ∑ (observé − attendu)² / attendu, avec attendu = (total ligne × total colonne) / n.
- **ddl :** (lignes − 1) × (colonnes − 1).
- **Condition de validité** (règle de Cochran) : au moins 80 % des effectifs attendus ≥ 5 et aucun < 1. Si elle est violée, **regrouper les modalités rares** ou ne pas se fier à la p-valeur.
- **Limite majeure ici :** avec 108 576 lignes, le test détecte des écarts minuscules. Une p-valeur très petite **ne prouve pas** une association utile : il faut regarder la force (V).
- Un test **rejette** H0 ; ne pas la rejeter ne **prouve** pas l'indépendance.

### 4.4 V de Cramér
V = √( χ² / (n × min(lignes − 1, colonnes − 1)) ), entre 0 (aucune association) et 1 (association parfaite).

| Repère de Cohen | Faible | Moyenne | Forte |
|---|---|---|---|
| Pour w (= V × √k) | 0,1 | 0,3 | 0,5 |
| Pour V, avec k = min(lignes, colonnes) − 1 | 0,1/√k | 0,3/√k | 0,5/√k |

(à confirmer : la division par √k est la lecture de Cohen pour les tables plus grandes que 2 × 2.) La fonction affiche aussi un **V corrigé du biais** (Bergsma, 2013), utile quand la table a beaucoup de cases.

**V ne dit pas le sens** de l'association : pour le sens, lire les profils et les résidus.

### 4.5 Résidus standardisés
Pour chaque case, (observé − attendu) / écart-type. Repère : **|résidu| > 2** signale une case inhabituelle ; avec beaucoup de cases, exiger plutôt **> 3** pour limiter les faux positifs. Positif = combinaison plus fréquente que sous l'indépendance, négatif = moins fréquente.

### 4.6 Cas particuliers

| Cas | Traitement |
|---|---|
| **Deux variables binaires** (`chgt_dir` × `rdv`) | Ajouter `test_2x2` : **rapport de cotes** (odds ratio) avec IC à 95 % et test exact de Fisher. 1 = aucune association |
| **Variable ordinale** (`risque`, `evo_risque`) | Passer `ordre_x` / `ordre_y` (voir `ORDRES`) pour respecter l'ordre. Le χ² et V **ignorent l'ordre**. Pour l'exploiter : corrélation de rang (Spearman ou Kendall τ-b) sur les codes ordonnés **(à confirmer avec le cours)** |
| **Beaucoup de modalités** (`dept` : 88) | Les effectifs attendus deviennent petits : vérifier la condition ; regrouper (par `code_cr`, ou en grandes régions) ou se limiter à la carte des taux |
| **Variables emboîtées** (`dept` et `code_cr`) | Un département appartient à une caisse : V proche de 1 **attendu**, c'est une redondance, pas une découverte |
| **Cible `rdv`** | Compléter par `taux_par_modalite` et `barres_taux` : taux, intervalle de confiance et écart au taux global (10,33 %) |

---

### 4.7 Une méthode par type de paire

Les 45 paires se répartissent en **6 types**, selon la nature des deux variables. Chaque type a sa fonction ; `analyser_paire(x, y)` **choisit la bonne** d'après le nom des variables et les oriente automatiquement.

| Type (nombre de paires) | Fonction | Ce qu'elle calcule | Ce que la mesure dit |
|---|---|---|---|
| **nominale × nominale** (15) | `analyser_nominale_nominale` | table, profils, χ², V de Cramér, résidus | force de l'association, sans notion de sens |
| **nominale × ordinale** (12) | `analyser_nominale_ordinale` | χ² et V (ignorent l'ordre), **Kruskal-Wallis** avec ε² (utilise l'ordre), rang médian et moyen de l'ordinale par modalité | les modalités nominales se placent-elles plus haut ou plus bas sur l'échelle ordinale ? |
| **binaire × nominale** (12) | `analyser_binaire_nominale` | taux de la binaire par modalité avec IC, χ², V, résidus | quelles modalités ont un taux plus fort ou plus faible |
| **binaire × ordinale** (4) | `analyser_binaire_ordinale` | taux par niveau dans l'ordre, **test de tendance de Cochran-Armitage**, Kendall τ-b, Spearman ρ, χ² et V | le taux monte-t-il ou descend-il régulièrement avec le niveau ? |
| **ordinale × ordinale** (1) | `analyser_ordinale_ordinale` | **Spearman ρ, Kendall τ-b, gamma de Goodman-Kruskal** (de −1 à 1), χ² et V | les deux échelles évoluent-elles dans le même sens ? |
| **binaire × binaire** (1) | `analyser_binaire_binaire` | taux, différence et **rapport de taux** (IC), **rapport de cotes** et Fisher, χ² (V = φ) | de combien le taux change-t-il d'un groupe à l'autre ? |

**Orientation automatique** (`analyser_paire`) : la nominale est placée en x pour nominale × ordinale et binaire × nominale ; l'ordinale en x pour binaire × ordinale ; `rdv` en y pour binaire × binaire.

**Pourquoi des méthodes différentes ?**
- Le **χ² et V ignorent l'ordre** : pour une variable ordinale, ils ratent un lien du type « plus le risque est faible, plus le taux baisse ». Les mesures de rang (Spearman, Kendall, gamma) et la tendance de Cochran-Armitage l'utilisent.
- Pour une binaire, un **taux par modalité** est plus parlant qu'une table 2 × k.
- Kruskal-Wallis, Cochran-Armitage, Kendall τ-b, gamma et les repères de ε² (0,01 faible ; 0,06 moyen ; 0,14 fort) ne figurent **pas** dans la consigne : ce sont des propositions **(à confirmer avec le cours)**. Le χ² et V restent la base.

---

## 5. Valeurs manquantes

Le paramètre `manquants` des fonctions a deux valeurs :
- `"exclure"` (défaut) : les lignes où x ou y manque sont retirées, **pour les tests** ;
- `"modalite"` : l'absence devient la modalité « (manquant) », **pour la décrire**.

Toujours **indiquer le nombre de lignes utilisées** (affiché par `test_chi2`). **Données utilisées : après nettoyage** (`DATA/cleaned/base_prospect_nettoyee.csv`, `scripts/univarie/nettoyage_des_donnees.py`). Les manquants de `risque`, `evo_risque` et `type_com` y sont imputés par tirage aléatoire empirique ; ils n'existent donc plus ici. `charger_donnees_nettoyees()` remet seulement « Non renseigné » de `chgt_dir` en manquant, pour garder une variable binaire. Reste `chgt_dir` (32,94 %), dont le manque n'est pas aléatoire (voir R4 du journal) : l'exclusion peut biaiser les résultats, à discuter. Les valeurs imputées sont tirées au hasard dans la distribution observée : elles diluent légèrement les associations impliquant ces variables.

---

## 6. Beaucoup de paires : la correction de Bonferroni

Tester 45 paires multiplie le risque d'un faux positif. `toutes_les_paires` fournit la p-valeur multipliée par le nombre de tests (`p_bonferroni`). En pratique, avec cet effectif, **presque toutes les p-valeurs sont minuscules** : classer les paires par **V** (la force), pas par p.

---

## 7. Points de l'analyse univariée à vérifier dans cette partie

Ils viennent du [journal](../../../JOURNAL_ETUDE.md) (R2 à R7) ; aucun n'est tranché.

| Paire | Question |
|---|---|
| `actionnaire` × `forme_jur_simpl` | « Pas d'actionnaire » est-il une absence d'information pour les SA et SAS ? |
| `chgt_dir` (manquant) × `forme_jur_simpl` | Le manque dépend-il de la forme juridique (V = 0,566 déjà observé, R4) ? |
| `risque` × `evo_risque` | Ces deux variables sont-elles redondantes ? |
| `risque` × `rdv` | La classe 1-6 (contraire au sujet) se comporte-t-elle comme les autres ? |
| `dept` × `code_cr` | Redondance attendue ; vérifier le département 40 (deux caisses) |
| toute variable × `rdv` | Quelles caractéristiques font varier le taux de rendez-vous ? |

---

## 8. Organisation des notebooks

- [`00_variables_categorielles.ipynb`](00_variables_categorielles.ipynb) : **vue d'ensemble** des 10 variables catégorielles (nature, modalités, manquants, mode, paires à étudier). À lire en premier.
- **Un notebook par type de paire** (6 au total) : `01_nominale_x_nominale`, `02_nominale_x_ordinale`, `03_binaire_x_nominale`, `04_binaire_x_ordinale`, `05_ordinale_x_ordinale`, `06_binaire_x_binaire`.
- Chaque notebook : chargement, rappel de la méthode du type, **synthèse de toutes les paires du type** (`synthese_type`), puis une section par paire (`analyser_paire`) avec une cellule **Interprétation** à rédiger après lecture des résultats, et une conclusion du type.
- Pour une paire qui mérite un approfondissement, créer un notebook à part : `variable1_x_variable2.ipynb`.
- Chargement type :

```python
import sys
from pathlib import Path

RACINE = next(d for d in [Path.cwd(), *Path.cwd().parents] if (d / "DATA").is_dir())
sys.path.insert(0, str(RACINE / "scripts"))
import outils_univarie as ou
import outils_bivarie as ob

df = ob.charger_donnees_nettoyees()   # données après nettoyage (DATA/cleaned/)
ob.analyser_paire(df["forme_jur_simpl"], df["rdv"])   # choisit la méthode selon le type de paire
```

---

## 9. Fonctions disponibles (`outils_bivarie.py`)

| Fonction | Rôle |
|---|---|
| `croiser(x, y, ...)` | Table d'effectifs sans totaux |
| `table_contingence(x, y, ...)` | Table avec totaux |
| `profils(x, y, sens, ...)` | Pourcentages par ligne, colonne ou total |
| `effectifs_theoriques(t)` | Effectifs attendus sous l'indépendance |
| `residus_standardises(x, y, ...)` | Où se situe l'écart |
| `test_chi2(x, y, ...)` | χ², ddl, p, V, V corrigé, conditions |
| `test_2x2(x, y, ...)` | Rapport de cotes et Fisher (variables binaires) |
| `taux_par_modalite(x, cible, ...)` | Taux, IC de Wilson et écart au taux global |
| `toutes_les_paires(df, ...)` | Les 45 paires classées par V, avec Bonferroni |
| `carte_chaleur(x, y, mode, ...)` | Effectifs, pourcentages ou résidus en couleurs |
| `barres_empilees(x, y, ...)` | Répartition de y dans chaque modalité de x |
| `barres_taux(x, cible, ...)` | Taux avec IC et taux global |
| `carte_v(tableau)` | Matrice des V de Cramér |
| `analyser(x, y, ...)` | Enchaîne table, profils, test, résidus et graphiques |
| `paires_du_type(type_)` | Liste des paires d'un type |
| `synthese_type(df, type_)` | Tableau de synthèse : une ligne par paire, avec la mesure propre au type |
| `type_paire(a, b)` | Type d'une paire (par exemple « binaire × nominale ») |
| `analyser_paire(x, y)` | **Choisit et lance** la méthode adaptée au type de la paire |
| `analyser_nominale_nominale`, `analyser_nominale_ordinale`, `analyser_binaire_nominale`, `analyser_binaire_ordinale`, `analyser_ordinale_ordinale`, `analyser_binaire_binaire` | Une méthode par type de paire (voir 4.7) |
| `test_kruskal(x_nominale, y_ordinale)` | Kruskal-Wallis et ε² |
| `test_tendance(x_ordinale, cible)` | Tendance de Cochran-Armitage |
| `gamma_goodman_kruskal(x, y)` | Gamma entre deux ordinales |
| `risque_relatif(x, y)` | Différence et rapport de taux entre deux binaires |
| `charger_donnees_nettoyees()` | Charge `DATA/cleaned/base_prospect_nettoyee.csv` (`chgt_dir` : « Non renseigné » → manquant) |
| `resume_variables(df)` | Une ligne par variable catégorielle : nature, modalités, manquants, mode, modalité la plus rare |
| `modalites_par_variable(df)` | Effectifs de chaque modalité (variables à 12 modalités au plus) |
| `types_des_paires()` | Nombre de paires par combinaison de natures ; paires avec `rdv` |
| `nature(nom)` | Nominale, ordinale ou binaire |

Constantes : `NOMINALES`, `ORDINALES`, `BINAIRES`, `CATEGORIELLES`, `ORDRES`.

---

## 10. Règles à respecter

- N'écrire que des résultats **réellement obtenus**, et marquer les hypothèses comme telles.
- Distinguer **significatif** (p), **fort** (V) et **utile** (sens, taux, intérêt pour la campagne).
- Une association **n'est pas une cause** : une caisse qui obtient plus de rendez-vous peut avoir un autre profil d'entreprises, ou une autre façon d'appeler.
- Les graphiques s'affichent un par un dans les notebooks ; aucun fichier image.
- `DATA/` reste intact.
