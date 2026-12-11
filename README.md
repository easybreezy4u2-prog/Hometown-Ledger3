# Hometown Ledger - where should a finance graduate live?

FINN 43203 capstone. A Streamlit site that ranks 795 U.S. metro counties by how well they fit what a visitor cares about,
compares two counties side by side, draws charts and a map, and explains its method on a "How this works" tab.

## Run it
```
pip install -r requirements.txt
streamlit run app.py
```
To rebuild the data files (needs internet; `openpyxl` is only used here):
```
pip install pandas numpy openpyxl
python build_data.py
```

## Files
| File | Job |
|---|---|
| `app.py` | the website (form, ranking, comparison, charts, methodology) |
| `engine.py` | scoring: factor tables, percentile scores, weights, fit score |
| `factors.py` | the 8 factors: direction, unit, source, date |
| `style.py`, `.streamlit/config.toml` | the "Hometown Ledger" look |
| `build_data.py` | builds the data files and joins six sources onto the county table by county code |
| `data/` | the data the site reads (committed to the repo) |

## Data
Base table: the course county table (`student/counties.csv`, 795 counties). Joined by county code: Zillow ZORI rent (Aug 2026),
USDA ERS employment 2018/2023, Census Vintage-2024 population, NOAA monthly temperatures, OpenFEMA declarations 2015-2025,
Census county boundaries. `build_data.py` prints how many counties each join matched and a Benton County, AR spot check.

## Deploy
```
git init && git add . && git commit -m "Hometown Ledger"
gh repo create hometown-ledger --public --source=. --push
```
Then share.streamlit.io -> New app -> your repo, branch `main`, main file `app.py` -> Deploy.
