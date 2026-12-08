# Génère un rapport PDF par notebook d'analyse bivariée (tables, résultats et graphiques lus dans les sorties
# du notebook, plus les textes de méthode, d'interprétation et de conclusion). Le code est masqué ; aucune image
# n'est écrite sur le disque : les graphiques sont lus dans le notebook et intégrés directement au PDF.
# Aide : script produit avec Claude Code (IA), 07/12/2026
# Usage (depuis Application_BI/) : python scripts/generer_rapports_bivaries.py            (tous les rapports)
#                                  python scripts/generer_rapports_bivaries.py 03          (un seul : préfixe du notebook)
import html
import json
import re
import sys
import tempfile
from pathlib import Path

from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright

import explications_bivariees as ex  # encadrés « But / On observe / On en tire » de chaque tableau et graphique

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_NB = RACINE / "notebooks" / "analyse_bivariee" / "cat_x_cat"
DOSSIER_PDF = RACINE / "rapport" / "bivarie" / "cat_x_cat"
LEXIQUE = DOSSIER_NB / "LEXIQUE.md"  # formules et définitions, ajoutées en tête de chaque rapport

CSS = """
@page { size: A4 portrait; margin: 14mm 12mm 16mm 12mm; }
@page paysage { size: A4 landscape; margin: 12mm 10mm 14mm 10mm; }
section.paire { break-before: page; }
section.paysage { page: paysage; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10pt; line-height: 1.4; color: #1f2933; }
h1 { font-size: 18pt; color: #12355b; border-bottom: 3px solid #12355b; padding-bottom: 6px; }
h2 { font-size: 13.5pt; color: #12355b; border-bottom: 1px solid #c3ced9; padding-bottom: 3px; margin-top: 18px; }
h3 { font-size: 11pt; color: #1f4e79; }
h1, h2, h3 { break-after: avoid; }
table { border-collapse: collapse; margin: 6px 0; font-size: 7.5pt; }
th, td { border: 1px solid #c3ced9; padding: 2px 5px; text-align: right; vertical-align: top; }
th { background: #e8eef5; }
tr { break-inside: avoid; }
td.t, th.t { text-align: left; }
code { font-family: Consolas, monospace; font-size: 8.5pt; background: #f1f3f5; padding: 0 2px; }
pre { background: #f6f7f9; padding: 6px 8px; margin: 6px 0; font-family: Consolas, monospace; font-size: 6.8pt;
      line-height: 1.25; white-space: pre; overflow: hidden; border-left: 3px solid #c3ced9; }
img.fig { max-width: 100%; max-height: 118mm; display: block; margin: 8px auto; break-inside: avoid; }
.interp { background: #f2f7fc; border-left: 4px solid #1f4e79; padding: 2px 12px; margin: 10px 0; }
.conclusion { background: #f6f4ec; border-left: 4px solid #b08a2e; padding: 2px 12px; margin: 10px 0; }
.sommaire li { margin: 1px 0; }
.but { background: #eef6ee; border-left: 4px solid #3d7a3d; padding: 4px 10px; margin: 10px 0 4px; break-after: avoid; }
.obs { background: #fdf6ec; border-left: 4px solid #c7771c; padding: 1px 10px; margin: 4px 0 14px; break-inside: avoid; }
.obs p { margin: 4px 0; }
.lexique { break-before: page; break-after: page; font-size: 9.5pt; }
.lexique td, .lexique th { text-align: left; font-size: 8.5pt; }
"""

PIED = ("<div style='width:100%;font-size:8px;text-align:center;color:#777'>"
        "<span class='pageNumber'></span> / <span class='totalPages'></span></div>")

MD = MarkdownIt("commonmark").enable("table")

# Largeurs utiles (px à 96 dpi) : A4 portrait 186 mm, A4 paysage 277 mm, moins le remplissage des blocs de texte
LARGEUR_PORTRAIT, LARGEUR_PAYSAGE = 703, 1047
JS_AJUSTER = """([portrait, paysage]) => {
  const marge = 22;
  document.querySelectorAll('section.paire').forEach(s => {
    const pres = Array.from(s.querySelectorAll('pre'));
    const besoin = Math.max(0, ...pres.map(e => e.scrollWidth));
    if (besoin > portrait - marge) {
      s.classList.add('paysage');
      if (besoin > paysage - marge) {          // encore trop large : on réduit la police de ces blocs
        pres.forEach(e => { for (let i = 0; i < 6 && e.scrollWidth > paysage - marge; i++) {   // itératif : le rendu n'est pas parfaitement linéaire
          e.style.fontSize = (parseFloat(getComputedStyle(e).fontSize) * 0.97 * (paysage - marge) / e.scrollWidth) + 'px'; } });
      }
    }
  });
}"""


def _markdown(texte):
    corps = MD.render(texte)
    # Les liens vers des fichiers locaux deviennent du texte (ils révéleraient un chemin du PC) ; liens web conservés.
    return re.sub(r'<a href="(?!https?:)[^"]*"[^>]*>(.*?)</a>', r"\1", corps, flags=re.S)


def _texte(valeur):
    """Un notebook (JSON) stocke un texte soit en chaîne, soit en liste de lignes."""
    return "".join(valeur) if isinstance(valeur, list) else valeur


def _sortie(o):
    """HTML d'une sortie de cellule de code : texte brut, tableau ou image. Les erreurs sont signalées."""
    if o["output_type"] == "stream":
        texte = _texte(o["text"])
        return f"<pre>{html.escape(texte.rstrip())}</pre>" if texte.strip() else ""
    if o["output_type"] == "error":
        return f"<pre style='color:#a00'>ERREUR : {html.escape(o['ename'])} {html.escape(o['evalue'])}</pre>"
    donnees = o.get("data", {})
    if "image/png" in donnees:
        return f"<img class='fig' src='data:image/png;base64,{_texte(donnees['image/png']).strip()}'>"
    if "text/html" in donnees:
        tableau = _texte(donnees["text/html"])
        tableau = re.sub(r"<style.*?</style>", "", tableau, flags=re.S)  # styles pandas inutiles
        return tableau
    texte = _texte(donnees.get("text/plain", ""))
    if texte.startswith("<Figure size"):  # doublon du graphique
        return ""
    return f"<pre>{html.escape(texte.rstrip())}</pre>" if texte.strip() else ""


def _classe(texte):
    """Classe CSS d'une cellule markdown : interprétation et conclusion sont mises en évidence."""
    if texte.startswith("### Interprétation"):
        return "interp"
    if texte.startswith("## Conclusion"):
        return "conclusion"
    return ""


def _segments(texte):
    """Découpe la sortie texte d'une paire en blocs (genre, lignes) : table, profils, tests, taux…"""
    lignes = texte.splitlines()
    segments, genre, courant, entetes = [], None, [], 0

    def fermer():
        if any(l.strip() for l in courant):
            segments.append((genre, "\n".join(courant).strip("\n")))

    for i, l in enumerate(lignes):
        suite = next((s for s in lignes[i + 1:] if s.strip()), "")
        nouveau = None
        if l.startswith("Table de contingence") or (l.startswith("y ") and entetes == 0):
            nouveau = "contingence"
        elif l.startswith("Pourcentages par ligne") or (l.startswith("y ") and entetes == 1 and genre == "contingence"):
            nouveau = "profil"
        elif l.startswith("H0 : les deux"):
            nouveau = "chi2"
        elif l.startswith("H0 : le taux"):
            nouveau = "tendance"
        elif l.startswith("H0 :") and "distribuée" in l:
            nouveau = "kruskal"
        elif l.startswith("Rang de "):
            nouveau = "rangs"
        elif l.startswith("Taux global"):
            nouveau = "taux" if "effectif" in suite else "ignorer"
        elif l.startswith("Taux de "):
            nouveau = "rapports"
        elif l.startswith("Kendall τ-b") or (l.startswith("Lignes utilisées") and genre != "chi2"):
            nouveau = "correlations"
        if l.startswith("y "):
            entetes += 1
        if nouveau and nouveau != genre:
            # « === a × b === » reste collé au premier tableau
            if genre is not None or nouveau != "contingence":
                fermer()
                courant = []
            genre = nouveau
        courant.append(l)
    fermer()
    return [(g, s) for g, s in segments if g != "ignorer"]


TYPES = {"01": "nominale × nominale", "02": "nominale × ordinale", "03": "binaire × nominale",
         "04": "binaire × ordinale", "05": "ordinale × ordinale", "06": "binaire × binaire"}


def _sorties_paire(paire, sorties):
    """Tableaux et graphiques d'une paire, chacun précédé de son but et suivi de ce qu'on observe et en tire."""
    parties, texte, graphiques = [], "", list(ex.GRAPHIQUES[paire.type])

    def vider():
        nonlocal texte
        for genre, bloc in _segments(texte):
            avant, apres = paire.bloc(genre) if genre else ("", "")
            parties.append(f"{avant}<pre>{html.escape(bloc)}</pre>{apres}")
        texte = ""

    for o in sorties:
        if o["output_type"] == "stream":
            texte += _texte(o["text"])
        elif "image/png" in o.get("data", {}):
            vider()
            avant, apres = paire.graphique(graphiques.pop(0))
            parties.append(avant + _sortie(o) + apres)
        else:
            vider()
            parties.append(_sortie(o))
    vider()
    if graphiques:
        raise ValueError(f"{paire.x.name} × {paire.y.name} : graphiques attendus non trouvés : {graphiques}")
    return parties


def construire_html(chemin):
    nb = json.loads(chemin.read_text(encoding="utf-8"))
    parties, sommaire, ouverte = [], [], False
    paire, n_vue = None, 0
    for cellule in nb["cells"]:
        if cellule["cell_type"] == "markdown":
            texte = _texte(cellule["source"])
            rendu = _markdown(texte)
            if re.match(r"## 4\.\d+ ", texte):  # une page par paire
                titre_brut = texte.splitlines()[0]
                titre = titre_brut.lstrip("# ").replace("`", "").strip()
                sommaire.append(titre)
                if ouverte:
                    parties.append("</section>")
                parties.append("<section class='paire'>")
                ouverte = True
                paire = ex.Paire(*re.findall(r"`(\w+)`", titre_brut)[:2])
            classe = _classe(texte)
            parties.append(f"<div class='{classe}'>{rendu}</div>" if classe else rendu)
        elif cellule["cell_type"] == "code":  # code masqué : on garde les résultats, chacun expliqué
            sorties = cellule.get("outputs", [])
            if paire is not None:
                parties.extend(_sorties_paire(paire, sorties))
                paire = None
                continue
            for o in sorties:
                rendu = _sortie(o)
                if not rendu:
                    continue
                avant, apres = "", ""
                if chemin.stem[:2] in TYPES and ("synthese_type" in _texte(cellule["source"])
                                                 or _texte(cellule["source"]).strip() == "synthese"):
                    avant, apres = ex.synthese(TYPES[chemin.stem[:2]])
                elif chemin.stem.startswith("00") and _texte(cellule["source"]).strip().splitlines()[-1] != "df.shape":
                    avant, apres = ex.vue_ensemble(n_vue)
                    n_vue += 1
                parties.append(avant + rendu + apres)
    if ouverte:
        parties.append("</section>")
    liste = "".join(f"<li>{html.escape(t)}</li>" for t in sommaire)
    corps = "".join(parties)
    if liste:  # sommaire après le premier titre (le titre h1 est la première cellule)
        fin_titre = corps.find("</h1>") + 5
        corps = corps[:fin_titre] + f"<h3>Paires étudiées</h3><ol class='sommaire'>{liste}</ol>" + corps[fin_titre:]
    # lexique après le titre et le sommaire, avant la première section « ## » du notebook
    lexique = f"<div class='lexique'>{_markdown(LEXIQUE.read_text(encoding='utf-8'))}</div>"
    debut = corps.find("<h2>")
    corps = corps[:debut] + lexique + corps[debut:] if debut >= 0 else corps + lexique
    return f"<!doctype html><html lang='fr'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{corps}</body></html>"


def main(prefixe=""):
    DOSSIER_PDF.mkdir(parents=True, exist_ok=True)
    notebooks = sorted(p for p in DOSSIER_NB.glob("*.ipynb") if p.name.startswith(prefixe))
    with sync_playwright() as p:
        navigateur = p.chromium.launch(channel="chrome")
        for nb in notebooks:
            with tempfile.TemporaryDirectory() as tmp:
                page_html = Path(tmp) / "rapport.html"
                page_html.write_text(construire_html(nb), encoding="utf-8")
                page = navigateur.new_page(viewport={"width": LARGEUR_PORTRAIT, "height": 1000})
                page.goto(page_html.as_uri(), wait_until="load")
                page.evaluate(JS_AJUSTER, [LARGEUR_PORTRAIT, LARGEUR_PAYSAGE])
                sortie = DOSSIER_PDF / f"Rapport_{nb.stem}.pdf"
                page.pdf(path=str(sortie), prefer_css_page_size=True, print_background=True,
                         display_header_footer=True, header_template="<span></span>", footer_template=PIED)
                page.close()
            print(f"PDF généré : {sortie.relative_to(RACINE)} ({sortie.stat().st_size / 1e6:.1f} Mo)")
        navigateur.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
