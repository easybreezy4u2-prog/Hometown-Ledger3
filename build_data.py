"""
build_data.py - builds the two data files the website reads.     Run:  python build_data.py

BASE TABLE  = the course county table (student/counties.csv, 795 counties, key = fips as TEXT).
NEW SOURCES = joined onto it BY COUNTY CODE (fips):
   1. Zillow Observed Rent Index (ZORI), county, latest month           -> rent
   2. USDA ERS county employment (BLS LAUS), 2018 and 2023              -> job growth
   3. Census Bureau Vintage-2024 county population estimates            -> population (+ density)
   4. NOAA county monthly average temperatures (via the Johns Hopkins county table) + land area -> weather, density
   5. OpenFEMA disaster declarations 2015-2025 (course file disasters.csv) -> disaster count
   6. Census Bureau county boundaries (GeoJSON)                         -> county center points (family distance) + map
Every join prints how many counties received a value, then Benton County, AR is printed as a spot check.
Downloads are cached in data_raw/ (never pushed to GitHub, see .gitignore).
Needs:  pip install pandas numpy openpyxl
"""
import json
import math
import os
import urllib.request

import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=pd.errors.PerformanceWarning)

COURSE = "https://raw.githubusercontent.com/canpacheco/fda-data/main/"
SRC = {
    "counties":  COURSE + "student/counties.csv",
    "disasters": COURSE + "student/disasters.csv",
    "rents_chk": COURSE + "student/rents.csv",
    "zori":      COURSE + "raw/zillow_zori_county.csv",
    "ers":       COURSE + "raw/ers_unemployment_income_2023.xlsx",
    "popest":    COURSE + "raw/census_popest_counties_2024.csv",
    "jhu":       ("https://raw.githubusercontent.com/JieYingWu/COVID-19_US_County-level_Summaries/"
                  "master/data/counties.csv"),
    "geo":       "https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json",
}
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]


def get(name):
    path = os.path.join("data_raw", name + os.path.splitext(SRC[name])[1])
    os.makedirs("data_raw", exist_ok=True)
    if not os.path.exists(path):
        print("downloading", SRC[name])
        urllib.request.urlretrieve(SRC[name], path)
    return path


def report(label, table, col):
    print(f"  join {label:34s}: {table[col].notna().sum():>4} of {len(table)} counties received a value")


# ---------------------------------------------------------------- base table
base = pd.read_csv(get("counties"), dtype={"fips": str})
base["fips"] = base["fips"].str.zfill(5)
assert base["fips"].is_unique and len(base) == 795
base = base[["fips", "county", "state", "metro", "home_value", "salary", "cost_of_living",
             "real_salary", "price_to_income", "years_to_buy"]]
print(f"BASE county table: {len(base)} counties\n")
t = base.copy()

# ---------------------------------------------------------------- 1. Zillow rent
z = pd.read_csv(get("zori"), dtype=str)
latest = z.columns[-1]
z["fips"] = z["StateCodeFIPS"].str.zfill(2) + z["MunicipalCodeFIPS"].str.zfill(3)
z = z.assign(rent=pd.to_numeric(z[latest], errors="coerce"))[["fips", "rent"]]
assert z["fips"].is_unique
t = t.merge(z, on="fips", how="left", validate="one_to_one")
RENT_MONTH = latest
# cross-check: the course rents.csv is the Zillow figure for December 2025, so compare that month
chk = pd.read_csv(get("rents_chk"), dtype={"fips": str})
zdec = pd.read_csv(get("zori"), dtype=str)
zdec["fips"] = zdec["StateCodeFIPS"].str.zfill(2) + zdec["MunicipalCodeFIPS"].str.zfill(3)
zdec["rent_dec25"] = pd.to_numeric(zdec["2025-12-31"], errors="coerce")
cmp = chk.merge(zdec[["fips", "rent_dec25"]], on="fips").dropna(subset=["rent", "rent_dec25"])
print(f"rent month used = {latest}. Check: my join of the Dec-2025 column equals the course rents.csv "
      f"(rounded) for {(abs(cmp['rent'] - cmp['rent_dec25']) < 1).mean():.0%} of {len(cmp)} counties")
report("Zillow rent", t, "rent")

# ---------------------------------------------------------------- 2. USDA ERS jobs
e = pd.read_excel(get("ers"), sheet_name=0, header=4, dtype={"FIPS_Code": str})
e["fips"] = e["FIPS_Code"].astype(str).str.zfill(5)
e = e[~e["fips"].str.endswith("000")]
e = e.assign(emp_2018=pd.to_numeric(e["Employed_2018"], errors="coerce"),
             emp_2023=pd.to_numeric(e["Employed_2023"], errors="coerce"))
e["job_growth_pct"] = (e["emp_2023"] / e["emp_2018"] - 1) * 100
t = t.merge(e[["fips", "emp_2018", "emp_2023", "job_growth_pct"]], on="fips", how="left", validate="one_to_one")
report("USDA ERS employment 2018->2023", t, "job_growth_pct")

# ---------------------------------------------------------------- 3. Census population
p = pd.read_csv(get("popest"), encoding="latin-1", dtype={"STATE": str, "COUNTY": str})
p = p[p["SUMLEV"].astype(str).str.zfill(3) == "050"].copy()
p["fips"] = p["STATE"].str.zfill(2) + p["COUNTY"].str.zfill(3)
p = p.rename(columns={"POPESTIMATE2024": "population"})[["fips", "population"]]
t = t.merge(p, on="fips", how="left", validate="one_to_one")
report("Census population 2024", t, "population")

# ---------------------------------------------------------------- 4. NOAA temperatures + land area
j = pd.read_csv(get("jhu"), dtype={"FIPS": str}, low_memory=False)
j["fips"] = j["FIPS"].str.zfill(5)
jj = pd.DataFrame({"fips": j["fips"],
                   "land_sq_mi": pd.to_numeric(j["Area in square miles - Land area"], errors="coerce")})
for m in MONTHS:
    jj[f"temp_{m}"] = pd.to_numeric(j[f"{m.capitalize()} Temp AVG / F"], errors="coerce")
jj = jj[~jj["fips"].str.endswith("000")]
t = t.merge(jj, on="fips", how="left", validate="one_to_one")
report("NOAA monthly temperatures", t, "temp_jan")
report("land area (for density)", t, "land_sq_mi")
t["density"] = (t["population"] / t["land_sq_mi"].where(t["land_sq_mi"] > 0)).round(2)
t = t.drop(columns=["land_sq_mi"])

# ---------------------------------------------------------------- 5. FEMA disasters
d = pd.read_csv(get("disasters"), dtype={"fips": str})
d["fips"] = d["fips"].str.zfill(5)
cnt = d.drop_duplicates(["fips", "disaster_id"]).groupby("fips").size().rename("disasters").reset_index()
t = t.merge(cnt, on="fips", how="left", validate="one_to_one")
print(f"  join FEMA declarations 2015-2025   : {t['disasters'].notna().sum():>4} of {len(t)} counties have at least one "
      f"(the other {t['disasters'].isna().sum()} are counted as 0)")
t["disasters"] = t["disasters"].fillna(0).astype(int)


# ---------------------------------------------------------------- 6. Census boundaries -> centers
def ring_area_centroid(ring):
    pts = np.asarray(ring, dtype=float)
    lat0 = math.radians(pts[:, 1].mean())
    x, y = pts[:, 0] * math.cos(lat0), pts[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cross = x * y1 - x1 * y
    a = cross.sum() / 2
    if abs(a) < 1e-12:
        return 0.0, pts[:, 0].mean(), pts[:, 1].mean()
    return abs(a), ((x + x1) * cross).sum() / (6 * a) / math.cos(lat0), ((y + y1) * cross).sum() / (6 * a)


def feature_centroid(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    tot = sx = sy = 0.0
    for poly in polys:
        for i, ring in enumerate(poly):
            area, cx, cy = ring_area_centroid(ring)
            s = 1 if i == 0 else -1
            tot += s * area
            sx += s * area * cx
            sy += s * area * cy
    return sx / tot, sy / tot


def round_coords(obj, nd=2):
    if isinstance(obj, float):
        return round(obj, nd)
    if isinstance(obj, list):
        out = [round_coords(o, nd) for o in obj]
        if out and isinstance(out[0], list) and out[0] and isinstance(out[0][0], float):
            dd = [out[0]]
            for q in out[1:]:
                if q != dd[-1]:
                    dd.append(q)
            return dd
        return out
    return obj


geo = json.load(open(get("geo")))
cen = pd.DataFrame([{"fips": str(f["id"]).zfill(5), **dict(zip(("lon", "lat"), feature_centroid(f["geometry"])))}
                    for f in geo["features"]])
t = t.merge(cen, on="fips", how="left", validate="one_to_one")
report("Census boundary center points", t, "lat")

# ---------------------------------------------------------------- spot check + save
print("\nCounties with a blank in each column:")
print(t.isna().sum()[lambda s: s > 0].to_string())
b = t[t["fips"] == "05007"].iloc[0]
print("\nSpot check - Benton County, AR (05007):")
for c in ["county", "state", "years_to_buy", "real_salary", "rent", "emp_2018", "emp_2023", "job_growth_pct",
          "population", "density", "disasters", "temp_jan", "temp_jul", "lat", "lon"]:
    v = b[c]
    print(f"  {c:15s} {round(v, 2) if isinstance(v, (int, float, np.floating)) else v}")

os.makedirs("data", exist_ok=True)
t = t.round({"job_growth_pct": 3, "lat": 4, "lon": 4})
t.to_csv("data/counties.csv", index=False)
with open("data/county_shapes.geojson", "w") as fh:          # all counties: used for the map outline
    json.dump({"type": "FeatureCollection", "features": [
        {"type": "Feature", "id": str(f["id"]).zfill(5), "properties": {},
         "geometry": {"type": f["geometry"]["type"], "coordinates": round_coords(f["geometry"]["coordinates"])}}
        for f in geo["features"]]}, fh, separators=(",", ":"))
with open("data/data_notes.json", "w") as fh:
    json.dump({"rent_month": RENT_MONTH}, fh)
print(f"\nwrote data/counties.csv ({len(t)} rows), data/county_shapes.geojson, data/data_notes.json")
