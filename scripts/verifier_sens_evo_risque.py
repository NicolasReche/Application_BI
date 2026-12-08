# Contrôle du sens de risque et d'evo_risque à partir des indicateurs financiers (données brutes, sans imputation).
# Résultat et lecture : JOURNAL_ETUDE.md, R9. Usage (depuis Application_BI/) : py -3.13 scripts/verifier_sens_evo_risque.py
# Aide : script produit avec Claude Code (IA), 07/12/2026
import pandas as pd, sys
sys.stdout.reconfigure(encoding="utf-8")
d = pd.read_csv("DATA/base_prospect.csv", encoding="latin-1")
d["perte"] = (d.ratio_benef < 0).where(d.ratio_benef.notna()) * 100
d["ben_baisse"] = (d.evo_benefice < 0).where(d.evo_benefice.notna()) * 100
def tab(par, ordre=None):
    g = d.groupby(par).agg(n=("rdv", "size"), med_ratio_benef=("ratio_benef", "median"), perte_pct=("perte", "mean"),
                           med_evo_benef=("evo_benefice", "median"), benef_en_baisse_pct=("ben_baisse", "mean"),
                           med_evo_effectif=("evo_effectif", "median"), med_endettement=("endettement", "median"))
    if ordre: g = g.reindex(ordre)
    print(g.round(2).to_string())
print("=== contrôle du sens connu de risque (7 = mauvais, 14 = bon)"); tab("risque", ["1-6", "7", "8-10", "11-13", "14"])
print("=== evo_risque"); tab("evo_risque")
