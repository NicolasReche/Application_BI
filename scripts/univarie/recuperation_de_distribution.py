"""
Récupération des données de distribution depuis les notebooks d'analyse univariée.

Parcourt chaque fichier *.ipynb dans notebooks/analyse_univariee/ et en extrait
les statistiques descriptives, résultats de tests statistiques et conclusions
sur les distributions, sans recalculer les données depuis le CSV brut.

Sorties générées dans outputs/ :
  - outputs/synthese_distributions.csv
  - outputs/rapport_distributions.md
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

NOTEBOOKS_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("../notebooks/analyse_univariee")
OUTPUT_DIR = Path("../outputs/univarie")


def cell_source(cell: dict) -> str:
    """Retourne le texte source d'une cellule de notebook."""
    src = cell.get("source", [])
    return "".join(src) if isinstance(src, list) else str(src)


def cell_stream_text(cell: dict) -> str:
    """Concatène les sorties de type 'stream' d'une cellule code."""
    parts = []
    for out in cell.get("outputs", []):
        if out.get("output_type") == "stream":
            txt = out.get("text", [])
            parts.append("".join(txt) if isinstance(txt, list) else str(txt))
    return "\n".join(p.strip() for p in parts if p.strip())


def extract_variable_name(nb_path: Path, cells: list[dict]) -> str:
    """Extrait le nom de la variable depuis le titre ou le nom du fichier."""
    if cells:
        first_src = cell_source(cells[0])
        m = re.search(r"`([^`]+)`", first_src)
        if m:
            return m.group(1).strip()
    return re.sub(r"^\d+_", "", nb_path.stem)


def extract_notebook_distribution(nb_path: Path) -> dict:
    """Extrait les informations de distribution d'un notebook .ipynb."""
    with open(nb_path, encoding="utf-8") as f:
        nb = json.load(f)

    cells = nb.get("cells", [])
    variable = extract_variable_name(nb_path, cells)

    var_type = "inconnue"
    description = ""
    test_normalite = ""
    comparer_lois = ""
    test_puissance = ""
    concentration = ""
    test_uniforme = ""
    conclusion = ""
    interpretation = ""

    for cell in cells:
        ctype = cell.get("cell_type")
        src = cell_source(cell)

        if ctype == "markdown":
            if re.search(r"^##\s+Conclusion\s*:", src, re.MULTILINE):
                conclusion = src.strip()
            elif re.search(r"^##\s+(?:\d+\.\s*)?Interprétation", src, re.MULTILINE):
                interpretation = src.strip()

        elif ctype == "code":
            if "ou.tableau_numerique" in src or "ou.test_normalite" in src:
                var_type = "numérique"
            elif "ou.tableau_categoriel" in src or "ou.test_uniforme" in src:
                var_type = "catégorielle"

            stream = cell_stream_text(cell)
            if not stream:
                continue

            if "ou.description(" in src:
                description = stream
            elif "ou.test_normalite(" in src:
                test_normalite = stream
            elif "ou.comparer_lois(" in src:
                comparer_lois = stream
            elif "ou.test_loi_puissance(" in src:
                test_puissance = stream
            elif "ou.concentration(" in src:
                concentration = stream
            elif "ou.test_uniforme(" in src:
                test_uniforme = stream

    return {
        "fichier": nb_path.name,
        "variable": variable,
        "type": var_type,
        "description": description,
        "test_normalite": test_normalite,
        "comparer_lois": comparer_lois,
        "test_loi_puissance": test_puissance,
        "concentration": concentration,
        "test_uniforme": test_uniforme,
        "conclusion": conclusion,
        "interpretation": interpretation,
    }


def write_markdown_report(records: list[dict], output_dir: Path) -> None:
    """Génère un rapport Markdown consolidé à partir des données extraites."""
    lines = [
        "# Synthèse des distributions (extraite des notebooks)",
        "",
        f"- **Source** : `{NOTEBOOKS_DIR}`",
        f"- **Notebooks analysés** : {len(records)}",
        "",
    ]

    for r in records:
        lines.append(f"## `{r['variable']}` ({r['type']}) — `{r['fichier']}`")
        lines.append("")

        if r["description"]:
            lines.append("### Description")
            lines.append("```text")
            lines.append(r["description"])
            lines.append("```")
            lines.append("")

        tests = [
            ("Normalité", r["test_normalite"]),
            ("Comparaison de lois", r["comparer_lois"]),
            ("Loi de puissance", r["test_loi_puissance"]),
            ("Concentration", r["concentration"]),
            ("Test d'uniformité", r["test_uniforme"]),
        ]
        non_empty_tests = [(label, val) for label, val in tests if val]
        if non_empty_tests:
            lines.append("### Tests statistiques")
            for label, val in non_empty_tests:
                lines.append(f"**{label}** :")
                lines.append("```text")
                lines.append(val)
                lines.append("```")
            lines.append("")

        if r["conclusion"]:
            lines.append(r["conclusion"])
            lines.append("")

        if r["interpretation"]:
            lines.append(r["interpretation"])
            lines.append("")

        lines.append("---")
        lines.append("")

    with open(output_dir / "rapport_distributions.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main() -> None:
    if not NOTEBOOKS_DIR.exists():
        raise FileNotFoundError(f"Dossier introuvable : {NOTEBOOKS_DIR}")

    notebooks = sorted(NOTEBOOKS_DIR.glob("*.ipynb"))
    if not notebooks:
        raise FileNotFoundError(f"Aucun notebook *.ipynb trouvé dans {NOTEBOOKS_DIR}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    records = [extract_notebook_distribution(nb_path) for nb_path in notebooks]

    df_out = pd.DataFrame(records)
    df_out.to_csv(OUTPUT_DIR / "synthese_distributions.csv", index=False, encoding="utf-8-sig")
    write_markdown_report(records, OUTPUT_DIR)

    print(f"Terminé : {len(records)} notebooks traités depuis {NOTEBOOKS_DIR}")
    print(f"- CSV  : {(OUTPUT_DIR / 'synthese_distributions.csv').resolve()}")
    print(f"- MD   : {(OUTPUT_DIR / 'rapport_distributions.md').resolve()}")


if __name__ == "__main__":
    main()
