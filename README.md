# Application BI — Prospection d'une compagnie d'assurances

| Emplacement | Contenu |
|---|---|
| [`JOURNAL_ETUDE.md`](JOURNAL_ETUDE.md) | Rapport vivant (source, à éditer) et point de reprise |
| [`rapport/`](rapport/) | `Rapport_BI.pdf`, généré depuis le journal ; `bivarie/cat_x_cat/` : un rapport PDF par notebook bivarié |
| [`sujet_et_consignes/`](sujet_et_consignes/) | Sujet du projet et consignes de travail (Markdown et PDF) |
| [`DATA/`](DATA/) | Données d'origine (**ne pas modifier**) ; `cleaned/` : fichier nettoyé (`base_prospect_nettoyee.csv`, produit par `scripts/univarie/nettoyage_des_donnees.py`) et classeur `base_prospect_propre.xlsx` (données propres, traitements par variable, points à savoir ; produit par `py -3.13 scripts/univarie/exporter_base_propre.py`) |
| [`notebooks/`](notebooks/) | Notebooks d'analyse (Python 3.13) ; `analyse_univariee/` : un notebook par variable ; `analyse_bivariee/cat_x_cat/` : méthode ([`METHODE.md`](notebooks/analyse_bivariee/cat_x_cat/METHODE.md)) et notebooks des paires catégorielle × catégorielle (`07_synthese_globale.ipynb` rassemble l'essentiel) ; `analyse_valeurs_manquantes.ipynb` ; `clustering/01_typologie.ipynb` : profils d'entreprises (fonctions dans `scripts/outils_clustering.py`) |
| [`ressources/`](ressources/) | Fichiers externes (hors `DATA/`) ; `cartes/departements-version-simplifiee.geojson` : contours des départements (dépôt public « france-geojson », IGN / Etalab), téléchargé le 10/12/2026 pour la carte de `clustering/01_typologie.ipynb` |
| [`scripts/`](scripts/) | Scripts Python |
| [`CLAUDE.md`](CLAUDE.md) | Règles de suivi pour l'assistant |

## Analyses
- Un notebook par variable, nommé `NN_variable.ipynb`, où `NN` est la position de la colonne dans le CSV (`01_code_cr`, `02_dept`, …).
- Calculs et graphiques communs : `scripts/univarie/outils_univarie.py`. Interprétation : dans chaque notebook.
- Analyse bivariée : calculs et graphiques communs dans `scripts/outils_bivarie.py` ; la méthode est décrite dans `notebooks/analyse_bivariee/cat_x_cat/METHODE.md`.
- Tout ré-exécuter (tous les notebooks), depuis `Application_BI/` :

```powershell
py -3.13 scripts/univarie/executer_analyses.py
```

Les textes d'interprétation ne se mettent pas à jour : les relire si les chiffres changent.

## Régénérer les PDF
Depuis le dossier `Application_BI/` :

```powershell
python scripts/univarie/generer_rapport_pdf.py
python scripts/univarie/generer_rapport_pdf.py sujet_et_consignes/CONSIGNE_ANALYSE_VARIABLES.md sujet_et_consignes/CONSIGNE_ANALYSE_VARIABLES.pdf
```

## Rapports de l'analyse bivariée
Les encadrés « But / On observe / On en tire » de chaque tableau et graphique sont calculés par `scripts/explications_bivariees.py`.
Rapports PDF de l'analyse bivariée : `python scripts/generer_rapports_bivaries.py` (tous) ou avec un préfixe (`03`) ; ils sont écrits dans `rapport/bivarie/cat_x_cat/` à partir des sorties des notebooks (tableaux, résultats, graphiques, interprétations), sans créer de fichier image. À relancer après toute ré-exécution d'un notebook bivarié.
