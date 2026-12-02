# Application BI — Prospection d'une compagnie d'assurances

| Emplacement | Contenu |
|---|---|
| [`JOURNAL_ETUDE.md`](JOURNAL_ETUDE.md) | Rapport vivant (source, à éditer) et point de reprise |
| [`rapport/`](rapport/) | `Rapport_BI.pdf`, généré depuis le journal |
| [`sujet_et_consignes/`](sujet_et_consignes/) | Sujet du projet et consignes de travail (Markdown et PDF) |
| [`DATA/`](DATA/) | Données d'origine (**ne pas modifier**) |
| [`notebooks/`](notebooks/) | Notebooks d'analyse (Python 3.13) ; `analyse_univariee/` : un notebook par variable ; `analyse_valeurs_manquantes.ipynb` |
| [`scripts/`](scripts/) | Scripts Python |
| [`CLAUDE.md`](CLAUDE.md) | Règles de suivi pour l'assistant |

## Analyses
- Un notebook par variable, nommé `NN_variable.ipynb`, où `NN` est la position de la colonne dans le CSV (`01_code_cr`, `02_dept`, …).
- Calculs et graphiques communs : `scripts/outils_univarie.py`. Interprétation : dans chaque notebook.
- Tout ré-exécuter (tous les notebooks), depuis `Application_BI/` :

```powershell
py -3.13 scripts/executer_analyses.py
```

Les textes d'interprétation ne se mettent pas à jour : les relire si les chiffres changent.

## Régénérer les PDF
Depuis le dossier `Application_BI/` :

```powershell
python scripts/generer_rapport_pdf.py
python scripts/generer_rapport_pdf.py sujet_et_consignes/CONSIGNE_ANALYSE_VARIABLES.md sujet_et_consignes/CONSIGNE_ANALYSE_VARIABLES.pdf
```
