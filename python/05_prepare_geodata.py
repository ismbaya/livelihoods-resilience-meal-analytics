"""
05_prepare_geodata.py - join LGA indicators to Kebbi LGA boundaries for QGIS
and the HTML dashboard.

Boundaries: Nigeria LGA polygons (2003 edition) shipped with the open-source
naijR package (github.com/ropensci/naijR, data-raw/extdata/nigeria-lgas).
Put new_lga_nigeria_2003.* in data/raw/boundaries/ before running, or use the
Kebbi extract already saved at data/geo/kebbi_lga_boundaries.geojson.

Outputs (data/geo/):
  kebbi_lga_boundaries.geojson   21 Kebbi LGA polygons
  kebbi_lga_indicators.geojson   polygons + indicators (for the web map)
  kebbi_state_outline.geojson    dissolved state boundary
  kebbi_livelihoods.gpkg         same two layers in one GeoPackage (lga_indicators, state_outline)
  lga_centroids.csv              label points
"""
from pathlib import Path
import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GEO = ROOT / "data" / "geo"
GEO.mkdir(parents=True, exist_ok=True)
src = ROOT / "data" / "raw" / "boundaries" / "new_lga_nigeria_2003.shp"
extract = GEO / "kebbi_lga_boundaries.geojson"

if src.exists():
    lga = gpd.read_file(src)
    lga = lga[lga["STATE"] == "Kebbi"][["STATE", "LGA", "AREA", "geometry"]].copy()
    lga.columns = ["state", "lga", "area_km2", "geometry"]
    lga["lga"] = lga["lga"].replace({"Birnin-Kebbi": "Birnin Kebbi"})
    lga = lga.set_crs(4326, allow_override=True)
    lga["geometry"] = lga.geometry.make_valid()
    lga.to_file(extract, driver="GeoJSON")
else:
    lga = gpd.read_file(extract)

ind = pd.read_csv(ROOT / "outputs" / "sql_results" / "lga_indicators.csv")
missing = set(ind["lga"]) - set(lga["lga"])
assert not missing, f"Survey LGAs with no boundary match: {missing}"

g = lga.merge(ind, on="lga", how="left")
g["surveyed"] = g["households"].notna().map({True: "Yes", False: "No"})
g["households"] = g["households"].fillna(0).astype(int)
g.to_file(GEO / "kebbi_lga_indicators.geojson", driver="GeoJSON")

gpkg = GEO / "kebbi_livelihoods.gpkg"
if gpkg.exists():
    gpkg.unlink()
g.to_file(gpkg, layer="lga_indicators", driver="GPKG")
outline = g.dissolve(by="state")[["geometry"]].reset_index()
outline.to_file(gpkg, layer="state_outline", driver="GPKG")
outline.to_file(GEO / "kebbi_state_outline.geojson", driver="GeoJSON")

cent = g.to_crs(32631).copy()
cent["geometry"] = cent.representative_point()
cent = cent.to_crs(4326)
pd.DataFrame({"lga": cent["lga"], "lat": cent.geometry.y.round(5), "lon": cent.geometry.x.round(5),
              "surveyed": cent["surveyed"]}).to_csv(GEO / "lga_centroids.csv", index=False)
print(f"{len(g)} LGA polygons, {int((g.surveyed == 'Yes').sum())} surveyed")
