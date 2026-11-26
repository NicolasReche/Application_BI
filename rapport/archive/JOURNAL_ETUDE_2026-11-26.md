# Journal de projet — Prospection d'une compagnie d'assurances

**ECUE Application Business Intelligence** (M2 IA, 2026/27) — Enseignant : Vincent Labatut
Sources : [`sujet_assurances.pdf`](sujet/sujet_assurances.pdf) · [`DATA/base_prospect.csv`](DATA/base_prospect.csv)

---

## 📍 Point de reprise

- **Dernière mise à jour :** 26/11/2026
- **Où on en est :** sujet analysé, premier profilage global des données fait.
- **Prochaine action :** analyse univariée puis bivariée avant le nettoyage, en commençant variable par variable, avec un script Python reproductible, selon la [consigne d'analyse des variables](consignes/CONSIGNE_ANALYSE_VARIABLES.md).
- **Question en attente :** pourquoi exclure `rdv` du clustering ? Que fausserait son inclusion dans les conclusions ?

---

## 📊 Tableau d'avancement

Statuts : 🟢 terminé · 🟡 en cours · ⚪ à faire

| Phase | Tâche | Statut |
|---|---|---|
| 0. Cadrage | Compréhension du sujet et du pipeline | 🟢 |
| 1. Exploration | Aperçu global (types, manquants, extrêmes) | 🟢 |
| | Variables une par une (nature, codage, graphique, statistiques, anomalies) | ⚪ |
| | Analyse bivariée : num × num, cat × cat, cat × num (graphique, association, significativité) | ⚪ |
| 2. Nettoyage | Décisions de substitution ou suppression, justifiées | ⚪ |
| | Réitération de l'exploration jusqu'à disparition des problèmes | ⚪ |
| 3. Rendez-vous | Taux de pénétration par critères financiers et autres | 🟡 (premiers croisements) |
| | Analyse spatiale et cartes (département, caisse) | ⚪ |
| 4. Typologie | Au moins 2 méthodes de clustering, comparées | ⚪ |
| | Profils des clusters, croisés avec `code_cr`, `dept`, `rdv` | ⚪ |
| 5. Prédiction | Prédire `rdv` (modèle interprétable, validation croisée) | ⚪ |
| | Prédire le cluster (modèle interprétable, validation croisée) | ⚪ |
| 6. Implémentation | Script(s) exécutant tout le traitement depuis les fichiers d'origine | ⚪ |

---

## 📋 Cadre du projet

### Contexte
Base de 370 000 entreprises françaises, environ 108 000 prospects sélectionnés (notamment sur la situation financière), répartis entre les caisses régionales. Environ 12 000 ont accepté un premier rendez-vous selon le sujet. Objectif à long terme : +5 % de clientèle.

### Objectifs
1. Analyser le **taux de pénétration** selon les caractéristiques des entreprises.
2. **Segmenter** les entreprises (au moins 2 méthodes de clustering, **sans** `code_cr`, `dept`, `rdv`).
3. **Prédire** `rdv` et le profil avec un modèle le plus interprétable possible.

### Contraintes
- Binôme (un seul trinôme si effectif impair).
- Évaluation **uniquement pendant les 7 séances de 3 h**, sans rendu. **Le travail produit hors séance n'est pas pris en compte.**
- Python imposé ; tout le traitement doit s'exécuter sans intervention manuelle.
- Bibliothèques des cours et TP en priorité ; toute autre doit être justifiée.
- **Toute ressource externe doit être citée à l'endroit où elle est utilisée** (l'assistance d'une IA incluse). Aucune ressource d'un autre groupe.

### Dictionnaire des variables

| Variable | Signification |
|---|---|
| `code_cr` | Caisse régionale |
| `dept` | Département |
| `effectif` | Nombre d'employés |
| `ca_total_FL` | Chiffre d'affaires total (k) |
| `ca_export_FK` | Export (le sujet parle d'une part, les valeurs ressemblent à des montants : à vérifier) |
| `risque` | Santé financière : 7 = risque élevé, 14 = risque faible |
| `endettement` | Ratio d'endettement (capitaux propres / total bilan, selon le sujet) |
| `evo_benefice` | Taux d'évolution du bénéfice |
| `ratio_benef` | 100 × bénéfice / CA total |
| `evo_effectif` | Taux d'évolution de l'effectif |
| `evo_risque` | Évolution du risque |
| `age` | Âge de l'entreprise |
| `type_com` | Type de commune |
| `activite` | Secteur d'activité |
| `actionnaire` | Type d'actionnariat |
| `forme_jur_simpl` | Forme juridique simplifiée |
| `chgt_dir` | Changement de direction récent (0/1) |
| `rdv` | **Rendez-vous pris (0/1)** : résultat de la campagne |

> Les correspondances nom/signification ont été reconstituées depuis un tableau mal restitué par l'extraction texte du PDF : à vérifier sur la Table 1.

---

## 🔬 Résultats et analyses

### R1. Vue d'ensemble (26/11/2026)
- **108 576 lignes × 18 colonnes**, encodage **Latin-1**.
- 10 caisses, 88 départements, 11 secteurs d'activité.
- 55 lignes strictement dupliquées (pas d'identifiant d'entreprise : ce ne sont pas forcément des erreurs).
- **Taux de pénétration global : 11 213 / 108 576 ≈ 10,3 %** → classes très déséquilibrées.

### R2. Valeurs manquantes (26/11/2026)

| Variable | Manquants | Part |
|---|---|---|
| `chgt_dir` | 35 766 | 32,9 % |
| `ca_export_FK` | 6 477 | 6,0 % |
| `evo_risque` | 1 538 | 1,4 % |
| `type_com` | 1 079 | 1,0 % |
| `risque` | 936 | 0,9 % |

### R3. Anomalies à investiguer (26/11/2026)

| Observation | Enjeu | Décision |
|---|---|---|
| `risque` = « 1-6 » pour 2 435 lignes | Contredit la sélection supposée ≥ 7 | À décider |
| `risque` stocké en texte (`1-6`, `7`, `8-10`, `11-13`, `14`) | Variable ordinale à intervalles inégaux | À décider |
| `ca_total_FL` min = −162 | CA négatif suspect | À décider |
| `ca_export_FK` min = −8 581 ; Q1 = médiane = 1 | Possible valeur de remplissage (**hypothèse**) | À vérifier |
| `endettement` min = −20,12 (médiane 0,37, max 1,18) | Valeurs extrêmes | À décider |
| `effectif` max = 15 783 (médiane 21) | Longue traîne, sensible pour les distances | À décider |
| `ratio_benef` de −13 015 à 69 000 (médiane 3,11) | Valeurs extrêmes | À décider |
| `evo_benefice` de −1 764 à 3 334 (médiane 0,16) | Valeurs extrêmes | À décider |
| `evo_effectif` min = −1,06 ; max = 239,6 | Une baisse au-delà de −100 % est impossible s'il s'agit d'un taux relatif | À vérifier |
| `age` max = 124 | Plausible ou non | À vérifier |

### R4. Premiers croisements avec `rdv` (26/11/2026, données brutes)

**Effectif (5 groupes par quantiles)**

| Effectif | Entreprises | Taux de pénétration |
|---|---|---|
| 3–13 | 26 991 | 13,2 % |
| 14–17 | 16 715 | 11,9 % |
| 18–25 | 22 369 | 10,9 % |
| 26–44 | 21 077 | 8,7 % |
| > 44 | 21 424 | 6,5 % |

*Analyse :* le taux décroît régulièrement avec l'effectif ; le premier groupe accepte environ 2 fois plus que le dernier. C'est une **association**, pas une preuve de causalité. Significativité non encore testée.

**Risque**

| Risque | Entreprises | Taux |
|---|---|---|
| 1-6 | 2 435 | 9,5 % |
| 7 | 2 201 | 14,0 % |
| 8-10 | 26 971 | 11,9 % |
| 11-13 | 25 203 | 10,0 % |
| 14 | 50 830 | 9,5 % |

*Analyse :* de 7 à 14, le taux décroît ; la modalité « 1-6 » rompt cette tendance.

**Changement de direction**

| `chgt_dir` | Entreprises | Taux |
|---|---|---|
| 0 | 59 967 | 11,3 % |
| 1 | 12 843 | 10,3 % |
| manquant | 35 766 | 8,7 % |

*Analyse :* le taux diffère quand la valeur manque ; l'absence est peut-être informative (à tester avant de supprimer ou d'imputer).

---

## 🧭 Décisions méthodologiques

| Date | Décision | Justification | Alternative écartée |
|---|---|---|---|
| — | *Aucune décision prise pour l'instant* | | |

**Points de méthode à retenir**
- Prédire toujours « refus » donne ≈ 89,7 % d'exactitude sans trouver aucune entreprise intéressée : évaluer `rdv` aussi avec précision, rappel et F1.

---

## 🗓️ Historique des séances

### 26/11/2026 — Cadrage et premier profilage
- **Fait :** lecture du sujet, explication du pipeline, profilage global avec pandas, création de ce journal et de sa version PDF ([script](scripts/generer_rapport_pdf.py)).
- **Consigne :** rédaction de la [consigne d'analyse des variables](consignes/CONSIGNE_ANALYSE_VARIABLES.md) à partir des notes de l'étudiant, mise en forme et complétée avec Claude Code (IA).
- **Organisation :** consigne restructurée (but, analyse univariée et bivariée, nettoyage) ; dossier rangé en `sujet/`, `consignes/`, `rapport/`, `scripts/`, `figures/`, avec un `README.md`.
- **Consigne (nettoyage) :** ajout des notes de l'étudiant sur les valeurs manquantes ou erronées (suppression, statistique, symbole spécifique, tirage aléatoire), avec précisions proposées par Claude Code (IA). Aucune méthode n'est encore choisie pour les données.
- **Résultats :** R1 à R4.
- **Aide utilisée :** Claude Code (IA) pour l'explication, le code de profilage (annexe) et la rédaction de cette première version.
- **Reste à faire :** exploration variable par variable.

---

## 📚 Ressources utilisées

| Date | Ressource | Usage |
|---|---|---|
| 26/11/2026 | Claude Code (Anthropic) | Explication du sujet, profilage initial, rédaction du journal |

---

## 📎 Annexe — Code du profilage initial (R1 à R4)

```python
# Aide : code produit avec Claude Code (IA), 26/11/2026
import pandas as pd

d = pd.read_csv("DATA/base_prospect.csv", encoding="latin-1")

# R1, R2, R3
print(d.shape, d.dtypes)
print(d.isna().sum())
print(d.describe().T)
for c in ["code_cr", "risque", "evo_risque", "type_com", "actionnaire",
          "forme_jur_simpl", "chgt_dir", "rdv"]:
    print(c, d[c].value_counts(dropna=False).head(15))
print(d.activite.nunique(), d.dept.nunique(), d.code_cr.nunique(), d.duplicated().sum())

# R4
print(d.groupby("risque").rdv.agg(["count", "mean"]))
print(d.groupby(pd.qcut(d.effectif, 5, duplicates="drop"), observed=True).rdv.agg(["count", "mean"]))
print(d.groupby(d.chgt_dir.fillna(-1)).rdv.agg(["count", "mean"]))
```
