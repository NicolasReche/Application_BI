# Génère rapport/Rapport_BI.pdf à partir de JOURNAL_ETUDE.md (ne pas éditer le PDF à la main).
# Aide : script produit avec Claude Code (IA), 26/11/2026
# Usage : python scripts/univarie/generer_rapport_pdf.py                      (rapport)
#         python scripts/univarie/generer_rapport_pdf.py SOURCE.md SORTIE.pdf (autre document)
import re
import sys
import tempfile
from pathlib import Path

from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parent.parent.parent
SOURCE = RACINE / "JOURNAL_ETUDE.md"
SORTIE = RACINE / "rapport" / "Rapport_BI.pdf"

CSS = """
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1f2933; }
h1 { font-size: 19pt; color: #12355b; border-bottom: 3px solid #12355b; padding-bottom: 6px; }
h2 { font-size: 14pt; color: #12355b; border-bottom: 1px solid #c3ced9; padding-bottom: 3px; margin-top: 22px; }
h3 { font-size: 11.5pt; color: #1f4e79; }
h1, h2, h3 { break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 9.5pt; }
th, td { border: 1px solid #c3ced9; padding: 4px 7px; text-align: left; vertical-align: top; }
th { background: #e8eef5; }
tr { break-inside: avoid; }
code { font-family: Consolas, monospace; font-size: 9pt; background: #f1f3f5; padding: 0 3px; }
pre { background: #f1f3f5; padding: 9px; white-space: pre-wrap; }
blockquote { border-left: 3px solid #c3ced9; margin: 8px 0; padding: 0 12px; color: #52606d; }
img { max-width: 100%; }
a { color: #1f4e79; text-decoration: none; }
"""

PIED = ("<div style='width:100%;font-size:8px;text-align:center;color:#777'>"
        "<span class='pageNumber'></span> / <span class='totalPages'></span></div>")


def main(source=SOURCE, sortie=SORTIE):
    corps = MarkdownIt("commonmark").enable("table").render(source.read_text(encoding="utf-8"))
    # Les liens vers des fichiers locaux deviennent du texte : dans le PDF, ils révéleraient
    # un chemin du PC et ne marcheraient pas ailleurs. Les liens web sont conservés.
    corps = re.sub(r'<a href="(?!https?:)[^"]*"[^>]*>(.*?)</a>', r"", corps, flags=re.S)
    # <base> permet de résoudre les chemins relatifs au document source
    html = (f"<!doctype html><html lang='fr'><head><meta charset='utf-8'>"
            f"<base href='{source.parent.as_uri()}/'><style>{CSS}</style></head><body>{corps}</body></html>")

    with tempfile.TemporaryDirectory() as tmp:
        page_html = Path(tmp) / "rapport.html"
        page_html.write_text(html, encoding="utf-8")
        with sync_playwright() as p:
            navigateur = p.chromium.launch(channel="chrome")
            page = navigateur.new_page()
            page.goto(page_html.as_uri(), wait_until="load")
            page.pdf(path=str(sortie), format="A4", print_background=True,
                     display_header_footer=True, header_template="<span></span>", footer_template=PIED,
                     margin={"top": "16mm", "bottom": "18mm", "left": "15mm", "right": "15mm"})
            navigateur.close()
    print(f"PDF généré : {sortie}")


if __name__ == "__main__":
    main(*(RACINE / nom for nom in sys.argv[1:3]))
