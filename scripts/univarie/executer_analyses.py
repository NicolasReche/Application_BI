# Ré-exécute tous les notebooks du projet, à partir des fichiers d'origine.
# Aide : script produit avec Claude Code (IA), 26/11/2026
# Usage (Python 3.13), depuis Application_BI/ :  py -3.13 scripts/univarie/executer_analyses.py
# Les textes d'interprétation ne sont pas mis à jour : les relire si les chiffres changent.
import asyncio
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

DOSSIER = Path(__file__).resolve().parent.parent.parent / "notebooks"


def main():
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    notebooks = sorted(p for p in DOSSIER.rglob("*.ipynb") if ".ipynb_checkpoints" not in p.parts)
    if not notebooks:
        sys.exit(f"Aucun notebook trouvé dans {DOSSIER}")
    echecs = []
    for chemin in notebooks:
        nb = nbformat.read(chemin, as_version=4)
        try:
            NotebookClient(nb, timeout=300, kernel_name="python3",
                           resources={"metadata": {"path": str(chemin.parent)}}).execute()
        except Exception as erreur:  # on continue pour signaler tous les échecs
            echecs.append(chemin.name)
            print(f"ÉCHEC {chemin.name} : {erreur}")
        else:
            nbformat.write(nb, chemin)
            print(f"OK    {chemin.name}")
    print(f"{len(notebooks) - len(echecs)}/{len(notebooks)} notebook(s) exécuté(s)")
    if echecs:
        sys.exit(1)


if __name__ == "__main__":
    main()
