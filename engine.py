"""Scoring engine: turns the county table + the visitor's answers into fit scores.
No Streamlit in here, so it can be tested on its own."""
import numpy as np
import pandas as pd

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
TEMP_COLS = [f"temp_{m}" for m in MONTHS]
EARTH_RADIUS_MI = 3958.8


def haversine_miles(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_MI * np.arcsin(np.sqrt(a))


def factor_tables(df, temp_lo, temp_hi, preferred_density, family_fips=None):
    """Return (raw, basis).
    raw   = the number shown to the visitor, in its own unit.
    basis = the same number turned so that HIGHER ALWAYS MEANS BETTER (used for ranking)."""
    raw = pd.DataFrame(index=df.index)
    basis = pd.DataFrame(index=df.index)

    raw["afford"] = df["years_to_buy"]
    basis["afford"] = -df["years_to_buy"]

    raw["salary"] = df["real_salary"]
    basis["salary"] = df["real_salary"]

    raw["rent"] = df["rent"]
    basis["rent"] = -df["rent"]

    raw["jobs"] = df["job_growth_pct"]
    basis["jobs"] = df["job_growth_pct"]

    temps = df[TEMP_COLS]
    months_ok = ((temps >= temp_lo) & (temps <= temp_hi)).sum(axis=1).astype(float)
    months_ok = months_ok.where(temps.notna().all(axis=1))          # blank month -> blank factor
    raw["weather"] = months_ok
    basis["weather"] = months_ok

    density = df["density"].where(df["density"] > 0)
    raw["pace"] = density
    gap = (np.log10(density.clip(lower=0.1)) - np.log10(preferred_density)).abs()
    basis["pace"] = -gap

    raw["disasters"] = df["disasters"].astype(float)
    basis["disasters"] = -df["disasters"].astype(float)

    if family_fips is not None and family_fips in set(df["fips"]):
        home = df.loc[df["fips"] == family_fips].iloc[0]
        if pd.notna(home["lat"]):
            miles = haversine_miles(df["lat"], df["lon"], home["lat"], home["lon"])
            raw["family"] = miles
            basis["family"] = -miles
    if "family" not in raw:
        raw["family"] = np.nan
        basis["family"] = np.nan
    return raw, basis


def percentile_scores(basis):
    """0-100 per factor. Best county = 100, worst = 0, ties share the average rank."""
    out = pd.DataFrame(index=basis.index)
    for col in basis.columns:
        s = basis[col]
        n = s.notna().sum()
        out[col] = 100 * (s.rank(method="average") - 1) / (n - 1) if n > 1 else np.nan
    return out


def weights_from_points(points):
    """Chips -> weights. weight = chips / total chips, so weights always add to 100%."""
    total = sum(max(0, p) for p in points.values())
    if total <= 0:
        return {k: 0.0 for k in points}
    return {k: max(0, p) / total for k, p in points.items()}


def fit_scores(pct, weights):
    """Fit score = sum(weight x percentile) over the factors with weight > 0.
    A county with a blank value for any weighted factor gets no score (it is left out)."""
    active = [k for k, w in weights.items() if w > 0]
    contrib = pd.DataFrame({k: pct[k] * weights[k] for k in active}, index=pct.index)
    complete = contrib.notna().all(axis=1) if active else pd.Series(False, index=pct.index)
    fit = contrib.sum(axis=1).where(complete) if active else pd.Series(np.nan, index=pct.index)
    return fit, contrib
