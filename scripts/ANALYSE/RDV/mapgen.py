"""
Génère la carte choroplèthe des taux de pénétration des rendez-vous par département.

Lit `outputs/ANALYSE/RDV/taux_penetration_dept.csv` et produit :
  - `outputs/ANALYSE/RDV/carte_rdv_departements.png`

Utilise uniquement `json`, `urllib` et `matplotlib` (aucune dépendance SIG lourde requise).
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
RDV_DIR = PROJECT_ROOT / "outputs/ANALYSE/RDV"
DEPT_CSV = RDV_DIR / "taux_penetration_dept.csv"
GEOJSON_PATH = RDV_DIR / "departements.geojson"
OUT_PNG = RDV_DIR / "carte_rdv_departements.png"

GEOJSON_URL = (
    "https://raw.githubusercontent.com/gregoiredavid/france-geojson/"
    "master/departements-version-simplifiee.geojson"
)


def normalize_dept(val: object) -> str:
    """Normalise un code département (ex: 1 -> '01', 75 -> '75', '2A' -> '2A')."""
    s = str(val).strip().upper()
    if s.endswith(".0"):
        s = s[:-2]
    if s.isdigit() and len(s) == 1:
        return s.zfill(2)
    return s


def load_geojson() -> dict:
    """Charge le GeoJSON des départements (télécharge et met en cache si absent)."""
    if not GEOJSON_PATH.exists():
        RDV_DIR.mkdir(parents=True, exist_ok=True)
        print(f"Téléchargement du fond de carte : {GEOJSON_URL}")
        urllib.request.urlretrieve(GEOJSON_URL, GEOJSON_PATH)
    with open(GEOJSON_PATH, encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    if not DEPT_CSV.exists():
        raise FileNotFoundError(f"Fichier introuvable : {DEPT_CSV}")

    df = pd.read_csv(DEPT_CSV)
    df["dept_code"] = df["dept"].apply(normalize_dept)
    rate_map = dict(zip(df["dept_code"], df["taux_pct"]))

    geojson = load_geojson()

    patches = []
    values = []
    missing_patches = []

    for feat in geojson.get("features", []):
        code = normalize_dept(feat.get("properties", {}).get("code", ""))
        geom = feat.get("geometry", {})
        gtype = geom.get("type")
        coords = geom.get("coordinates", [])

        polys = [coords] if gtype == "Polygon" else coords if gtype == "MultiPolygon" else []
        for poly_coords in polys:
            if not poly_coords:
                continue
            ring = poly_coords[0]
            patch = Polygon(ring, closed=True)
            if code in rate_map:
                patches.append(patch)
                values.append(float(rate_map[code]))
            else:
                missing_patches.append(patch)

    fig, ax = plt.subplots(figsize=(9.5, 9))
    cmap = plt.cm.YlGnBu
    vmin, vmax = min(values), max(values)
    norm = mcolors.Normalize(vmin=vmin, vmax=vmax)

    if missing_patches:
        pc_miss = PatchCollection(missing_patches, facecolor="#eeeeee", edgecolor="#888888", linewidth=0.5)
        ax.add_collection(pc_miss)

    pc = PatchCollection(patches, cmap=cmap, norm=norm, edgecolor="#333333", linewidth=0.6)
    pc.set_array(values)
    ax.add_collection(pc)

    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.axis("off")

    cbar = fig.colorbar(pc, ax=ax, fraction=0.035, pad=0.02)
    cbar.set_label("Taux de pénétration RDV (%)", fontsize=10)

    ax.set_title("Taux de pénétration des rendez-vous par département", fontsize=13, pad=12)
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=160, bbox_inches="tight")
    plt.close(fig)

    print(f"Carte générée : {OUT_PNG.resolve()}")


if __name__ == "__main__":
    main()
