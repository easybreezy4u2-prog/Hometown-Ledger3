"""The factors the website scores counties on.  One entry = one thing a visitor may care about.

To add a factor of your own:
  1. add its column to data/counties.csv (build_data.py),
  2. add a dict here,
  3. add its calculation to engine.factor_tables(),
  4. give it a color in style.FACTOR_COLORS.
"""

def _money(v):   return f"${v:,.0f}"
def _rent(v):    return f"${v:,.0f}/mo"
def _years(v):   return f"{v:.1f} years"
def _growth(v):  return f"{v:+.1f}%"
def _months(v):  return f"{v:.0f} of 12"
def _dens(v):    return f"{v:,.0f} / sq mi" if v >= 10 else f"{v:,.1f} / sq mi"
def _count(v):   return f"{v:.0f}"
def _miles(v):   return f"{v:,.0f} mi"

FACTORS = [
    dict(key="afford", icon="🏠", label="Home affordability", column="Years of salary to buy a home (years)",
         fmt=_years, better="Lower is better",
         question="How much does being able to afford a home matter?",
         what="Typical home value divided by the cost-of-living-adjusted finance salary: how many years of salary a typical home costs.",
         source="Course county table (Zillow Home Value Index; state finance salary and cost-of-living teaching values)",
         date="home values to Dec 2025"),
    dict(key="salary", icon="💵", label="Salary power", column="Cost-of-living-adjusted finance salary ($)",
         fmt=_money, better="Higher is better",
         question="How much does what your paycheck can buy there matter?",
         what="Representative finance salary for the state divided by its cost-of-living index (100 = U.S. average), in dollars.",
         source="Course county table (state salary calibrated to BLS OES, cost of living to BEA Regional Price Parities; teaching values, not official statistics)",
         date="course table, Oct 2026"),
    dict(key="rent", icon="🔑", label="Rent", column="Typical monthly rent, Aug 2026 ($)",
         fmt=_rent, better="Lower is better",
         question="How much does low rent matter?",
         what="Zillow Observed Rent Index: typical monthly rent for all homes plus multifamily, in dollars.",
         source="Zillow Research, Zillow Observed Rent Index (ZORI), county, smoothed",
         date="August 2026"),
    dict(key="jobs", icon="📈", label="Job outlook", column="Employment change 2018-2023 (%)",
         fmt=_growth, better="Higher is better",
         question="How much does a growing job market matter?",
         what="Change in the number of employed residents from 2018 to 2023, in percent.",
         source="USDA Economic Research Service, county employment (Bureau of Labor Statistics LAUS)",
         date="2018 and 2023 annual averages"),
    dict(key="weather", icon="☀️", label="Comfortable weather", column="Comfortable months (of 12)",
         fmt=_months, better="More months is better",
         question="How much does comfortable weather matter?",
         what="Number of months whose average temperature falls inside the visitor's comfortable range.",
         source="NOAA NCEI county monthly average temperatures (nClimDiv), as compiled in the Johns Hopkins county table",
         date="table released 2020 (compiler does not state the averaging years)"),
    dict(key="pace", icon="🏙️", label="Pace of life", column="Population density (people per sq mi)",
         fmt=_dens, better="Closer to the visitor's preferred density is better",
         question="How much does the size and pace of the place matter?",
         what="Residents per square mile of land. Counties are scored by how close their density is to the density the "
              "visitor prefers, measured on a log scale (100 vs 200 is as far apart as 1,000 vs 2,000).",
         source="Census Bureau Vintage 2024 county population estimates divided by Census land area",
         date="July 1, 2024 population"),
    dict(key="disasters", icon="🌪️", label="Calm skies", column="Federal disaster declarations 2015-2025 (count)",
         fmt=_count, better="Fewer is better",
         question="How much does a low record of federal disasters matter?",
         what="Number of federal disaster declarations that covered the county, 2015 to 2025 (counties with none are counted as 0).",
         source="OpenFEMA Disaster Declarations Summaries v2 (course file)",
         date="declared 2015-2025"),
    dict(key="family", icon="🏡", label="Family nearby", column="Distance to family county (miles)",
         fmt=_miles, better="Closer is better",
         question="How much does living near family matter?",
         what="Straight-line (great-circle) distance in miles from the county's center point to the center point of "
              "the county where the visitor's family lives.",
         source="Census Bureau cartographic county boundaries (GeoJSON, joined by county code; center points computed here)",
         date="boundary file from the Plotly datasets repository"),
]
FACTOR_BY_KEY = {f["key"]: f for f in FACTORS}
KEYS = [f["key"] for f in FACTORS]
