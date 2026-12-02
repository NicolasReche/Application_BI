# Application BI — Règles de suivi du projet

Rapport vivant du projet : [`JOURNAL_ETUDE.md`](JOURNAL_ETUDE.md).

## Au début d'une séance
Lire `JOURNAL_ETUDE.md` (au minimum « Point de reprise » et « Tableau d'avancement ») et reprendre à cet endroit.

## Consignes de travail
Après toute modification de la consigne, régénérer son PDF : `python scripts/generer_rapport_pdf.py sujet_et_consignes/CONSIGNE_ANALYSE_VARIABLES.md sujet_et_consignes/CONSIGNE_ANALYSE_VARIABLES.pdf`.

Pour l'analyse des variables, suivre [`sujet_et_consignes/CONSIGNE_ANALYSE_VARIABLES.md`](sujet_et_consignes/CONSIGNE_ANALYSE_VARIABLES.md).

## Notebooks d'analyse univariée
- Un par variable dans `notebooks/analyse_univariee/`, nommé `NN_variable.ipynb` (`NN` = position de la colonne dans le CSV), créé au fur et à mesure.
- Même plan que `01_code_cr.ipynb` ; réutiliser `scripts/outils_univarie.py` au lieu de recopier du code. L'interprétation reste dans le notebook.
- Exécuter avec Python 3.13 ; après une modification des fonctions communes ou des données, lancer `py -3.13 scripts/executer_analyses.py` et relire les interprétations.

## Pendant le travail — mise à jour automatique, sans attendre qu'on le demande
Dès qu'une étape produit quelque chose (résultat, graphique, décision, erreur corrigée), mettre à jour le journal dans la même réponse, puis le signaler en une ligne :
- **Résultats et analyses :** ajouter un bloc daté numéroté à la suite (R5, R6, …) avec chiffres, interprétation et limites.
- **Décisions méthodologiques :** date, choix, justification, alternative écartée. Distinguer les décisions de l'étudiant des simples propositions.
- **Tableau d'avancement** et **Point de reprise :** les garder à jour.
- **Historique des séances :** une entrée par date, dans l'ordre chronologique ; compléter l'entrée du jour si elle existe.
- **Ressources utilisées :** noter toute ressource externe, y compris l'aide de l'IA (obligation anti-plagiat du sujet).

## PDF du rapport
`rapport/Rapport_BI.pdf` est généré depuis `JOURNAL_ETUDE.md`. Après chaque mise à jour du journal, le régénérer depuis `Application_BI/` avec `python scripts/generer_rapport_pdf.py`. Ne jamais le modifier à la main. Si la génération échoue (par exemple parce que le PDF est ouvert dans un lecteur qui le verrouille), le signaler.

## Règles
- N'écrire que des résultats réellement obtenus (code exécuté ou sortie fournie par l'étudiant). Marquer les hypothèses comme telles.
- Ne pas effacer l'historique : si un résultat change après nettoyage, ajouter le nouveau et indiquer qu'il remplace l'ancien.
- Les graphiques s'affichent un par un dans les notebooks : ne pas créer de dossier d'images ni de fichiers PNG. Les scripts vont dans `scripts/`, avec des liens relatifs depuis le journal.
- `DATA/` et le sujet (`sujet_et_consignes/sujet_assurances.pdf`) restent intacts.
- Organisation des dossiers : voir [`README.md`](README.md). Ranger chaque nouveau fichier dans le dossier correspondant.
- Le journal est rédigé en français ; la langue des réponses suit la règle globale.
- Rappel du sujet : seul le travail réalisé pendant les séances de l'ECUE est évalué.
