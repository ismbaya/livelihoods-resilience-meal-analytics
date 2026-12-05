"""
06_build_html.py - write the interactive web dashboard to docs/index.html.

Injects the clean household records (no names, IDs only) and the Kebbi LGA
GeoJSON into html/template.html. The page is self-contained apart from
Leaflet and Chart.js, which load from cdnjs. docs/ is set up for GitHub Pages.
"""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "clean" / "households_clean.csv")
keep = ["respondent_id", "lga", "sex", "age_group", "vulnerability_group", "training_received",
        "social_safety_net_enrolled", "income_before_ngn", "income_after_ngn", "income_change_ngn",
        "income_increased", "complaint_submitted", "complaint_resolved"]
records = json.loads(df[keep].to_json(orient="records"))
geo = json.loads((ROOT / "data" / "geo" / "kebbi_lga_boundaries.geojson").read_text(encoding="utf-8"))
for f in geo["features"]:
    f["properties"] = {"lga": f["properties"]["lga"]}
    # round coordinates to ~10 m to keep the page small
    def rnd(c):
        return [rnd(x) for x in c] if isinstance(c[0], list) else [round(c[0], 4), round(c[1], 4)]
    f["geometry"]["coordinates"] = rnd(f["geometry"]["coordinates"])

flags = int(((df["flag_household_id_duplicate"] == "Yes") | (df["flag_sex_group_mismatch"] == "Yes")).sum())
html = (ROOT / "html" / "template.html").read_text(encoding="utf-8")
html = (html.replace("__DATA__", json.dumps(records, separators=(",", ":")))
            .replace("__GEO__", json.dumps(geo, separators=(",", ":")))
            .replace("__N__", str(len(df))).replace("__FLAGS__", str(flags)))
out = ROOT / "docs" / "index.html"
out.write_text(html, encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size / 1024:.0f} KB)")
