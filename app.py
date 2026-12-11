"""Hometown Ledger - where should a finance graduate live?
FINN 43203 capstone.  Run locally:  streamlit run app.py
"""
import json
import os
import re

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import engine
import style
from factors import FACTORS, FACTOR_BY_KEY, KEYS

st.set_page_config(page_title="Hometown Ledger - where should a finance grad live?",
                   page_icon="🏡", layout="wide")
st.markdown(style.CSS, unsafe_allow_html=True)

# Streamlit renamed use_container_width -> width="stretch" in 1.52; support both so older installs do not crash
_VER = tuple(int(x) for x in re.findall(r"\d+", st.__version__)[:2])
STRETCH = {"width": "stretch"} if _VER >= (1, 52) else {"use_container_width": True}

HERE = os.path.dirname(os.path.abspath(__file__))          # paths are relative to the project folder
COLORS = style.FACTOR_COLORS


# ----------------------------------------------------------------------------- data
@st.cache_data
def load_counties():
    df = pd.read_csv(os.path.join(HERE, "counties.csv"), dtype={"fips": str})
    df["fips"] = df["fips"].str.zfill(5)                      # keep leading zeros
    df["label"] = df["county"] + ", " + df["state"]
    dup = df["label"].duplicated(keep=False)
    df.loc[dup, "label"] = df.loc[dup, "label"] + " (" + df.loc[dup, "fips"] + ")"
    return df


@st.cache_data
def load_shapes():
    with open(os.path.join(HERE, "county_shapes.geojson"), encoding="utf-8") as fh:
        return json.load(fh)


df = load_counties()
LABEL = dict(zip(df["fips"], df["label"]))
FIPS_BY_LABEL_ORDER = df.sort_values("label")["fips"].tolist()
N_COUNTIES = len(df)

DENSITY_CHOICES = {
    "Rural · about 10 per sq mi": 10,
    "Small town · about 60": 60,
    "Suburban · about 300": 300,
    "City · about 1,500": 1500,
    "Big city · about 6,000": 6000,
    "Urban core · about 25,000": 25000,
}
PRESETS = {
    "⚖️ Balanced": dict(pts=dict(afford=15, salary=10, rent=15, jobs=15, weather=15, pace=10, disasters=5, family=15),
                       temp=(60, 80), dens="Suburban · about 300"),
    "📈 Career builder": dict(pts=dict(jobs=35, salary=25, afford=10, rent=5, weather=5, pace=15, disasters=5, family=0),
                             temp=(55, 85), dens="City · about 1,500"),
    "💰 Stretch the dollar": dict(pts=dict(afford=30, rent=30, salary=20, jobs=10, weather=5, pace=0, disasters=5, family=0),
                                 temp=(55, 85), dens="Suburban · about 300"),
    "🌴 Sunshine seeker": dict(pts=dict(weather=45, rent=10, afford=10, salary=10, jobs=10, pace=10, disasters=5, family=0),
                              temp=(65, 82), dens="Suburban · about 300"),
    "🏡 Close to home": dict(pts=dict(family=40, rent=15, afford=10, salary=10, jobs=10, weather=5, pace=5, disasters=5),
                            temp=(55, 82), dens="Suburban · about 300"),
}
DEFAULT_PTS = PRESETS["⚖️ Balanced"]["pts"]

# default answers (set once per visitor session)
for _k in KEYS:
    st.session_state.setdefault(f"pts_{_k}", DEFAULT_PTS[_k])
st.session_state.setdefault("temp_range", (60, 80))
st.session_state.setdefault("dens_choice", "Suburban · about 300")
st.session_state.setdefault("family_fips", None)


def apply_preset(name):
    p = PRESETS[name]
    for k in KEYS:
        st.session_state[f"pts_{k}"] = p["pts"].get(k, 0)
    st.session_state["temp_range"] = p["temp"]
    st.session_state["dens_choice"] = next(d for d in DENSITY_CHOICES if d.startswith(p["dens"]))


def fmt(key, value):
    return "—" if pd.isna(value) else FACTOR_BY_KEY[key]["fmt"](value)


def fmt_pop(v):
    return "—" if pd.isna(v) else f"{v:,.0f}"


def html(s):
    st.markdown(s, unsafe_allow_html=True)


# ----------------------------------------------------------------------------- hero
html(f"""<div class="hero">
<div class="eyebrow">Hometown Ledger · FINN 43203 capstone</div>
<h1>Where should a finance grad <em>plant their roots?</em></h1>
<p>Spend 100 priority chips on what matters to you. We score {N_COUNTIES:,} U.S. metro counties against your answers,
rank them, and let you put any two head to head.</p>
<div class="chips"><span>{len(FACTORS)} factors</span><span>{N_COUNTIES:,} counties</span><span>6 data sources joined by county code</span><span>every number explained</span></div>
</div>""")
st.write("")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["1 · Your priorities", "2 · Ranking", "3 · Compare", "4 · Charts", "5 · How this works"])

# ----------------------------------------------------------------------------- tab 1: the form
family_set = st.session_state.get("family_fips") is not None

with tab1:
    st.subheader("Spend your priority chips")
    st.caption("Slide each factor to say how much it matters. Your weights are your chips divided by the chips you "
               "spent in total, so they always add up to 100%.")
    pc = st.columns(len(PRESETS))
    for col, name in zip(pc, PRESETS):
        col.button(name, on_click=apply_preset, args=(name,), key=f"preset_{name}", **STRETCH)

    left, right = st.columns([1.1, 1], gap="large")
    with left:
        for f in FACTORS:
            k = f["key"]
            off = k == "family" and not family_set
            st.slider(f"{f['icon']} {f['label']}", 0, 100, key=f"pts_{k}", disabled=off, help=f["question"])
            if off:
                st.caption("Pick the county where your family lives (right) to switch this factor on.")

    # effective chips: the family factor only counts once a family county is chosen
    pts = {k: int(st.session_state[f"pts_{k}"]) for k in KEYS}
    if not family_set:
        pts["family"] = 0
    weights = engine.weights_from_points(pts)
    spent = sum(pts.values())

    with right:
        if spent == 100:
            color, msg = style.EMERALD, "Exactly on budget."
        elif spent < 100:
            color, msg = style.GOLD, f"{100 - spent} chips unspent - weights still add to 100% of what you spent."
        else:
            color, msg = style.CORAL, f"{spent - 100} chips over budget - weights are scaled down to add to 100%."
        html(f"""<div class="card"><b>Chips spent: {spent} of 100</b>
<div class="meter" style="margin:8px 0 6px 0"><div style="width:{min(spent, 100)}%;background:{color}"></div></div>
<span class="small">{msg}</span></div>""")
        st.write("")
        st.markdown("##### Your weights")
        rows = []
        for f in FACTORS:
            k = f["key"]
            note = " <span class='small'>(pick a county)</span>" if (k == "family" and not family_set) else ""
            rows.append(f"""<div class="wrow"><div>{f['icon']} {f['label']}{note}</div>
<div class="wbar"><div style="width:{weights[k] * 100:.1f}%;background:{COLORS[k]}"></div></div>
<div class="pct">{weights[k] * 100:.1f}%</div><div class="chips">{pts[k]} chips</div></div>""")
        html("".join(rows))

        st.markdown("##### Your settings")
        st.slider("☀️ Comfortable temperature range (°F, monthly average)", 20, 100, key="temp_range",
                  help="A month counts as comfortable when its average temperature falls inside this range.")
        st.select_slider("🏙️ Preferred size and pace of place", options=list(DENSITY_CHOICES), key="dens_choice",
                         help="Counties closest to this population density score best on Pace of life.")
        st.selectbox("🏡 County where your family lives", options=[None] + FIPS_BY_LABEL_ORDER, key="family_fips",
                     format_func=lambda f: "None - skip this factor" if f is None else LABEL[f],
                     help="Type to search. Counties closer to it score better on Family nearby.")

# ----------------------------------------------------------------------------- scoring
temp_lo, temp_hi = st.session_state["temp_range"]
pref_density = DENSITY_CHOICES[st.session_state["dens_choice"]]
family_fips = st.session_state["family_fips"]

raw, basis = engine.factor_tables(df, temp_lo, temp_hi, pref_density, family_fips)
pct = engine.percentile_scores(basis)
fit, contrib = engine.fit_scores(pct, weights)

res = df[["fips", "label", "county", "state", "population", "lat", "lon"]].copy()
for k in KEYS:
    res[f"raw_{k}"] = raw[k]
    res[f"pct_{k}"] = pct[k]
    res[f"con_{k}"] = contrib[k] if k in contrib else np.nan
res["fit"] = fit
res["overall_rank"] = res["fit"].rank(ascending=False, method="min")
active = [k for k in KEYS if weights[k] > 0]
n_scored = int(res["fit"].notna().sum())
has_weights = len(active) > 0


def headers():
    """Plain column labels with units for tables."""
    return {f"raw_{f['key']}": f["column"] for f in FACTORS}


# ----------------------------------------------------------------------------- tab 2: ranking
with tab2:
    st.subheader("Your ranking")
    if not has_weights:
        st.warning("You have not spent any chips yet. Go to **1 · Your priorities** and give at least one factor some chips.")
    else:
        f1, f2, f3 = st.columns([1, 1, 1.4])
        min_pop = f1.select_slider("Smallest county to show", options=[0, 100000, 250000, 500000, 1000000],
                                   value=0, format_func=lambda v: "any size" if v == 0 else f"{v:,}+ people",
                                   help="Only hides smaller counties from the list. It never changes a county's score.")
        top_n = f2.select_slider("Counties to list", options=[10, 25, 50, 100], value=25)
        states = f3.multiselect("Only these states (leave empty for all)", sorted(df["state"].unique()))

        pool = res[res["fit"].notna() & (res["population"] >= min_pop)]
        if states:
            pool = pool[pool["state"].isin(states)]
        pool = pool.sort_values("fit", ascending=False)
        top = pool.head(top_n).copy()

        if pool.empty:
            st.info("No county matches those filters. Try a smaller minimum size or fewer states.")
        else:
            medals = ["🥇", "🥈", "🥉"]
            cards = []
            for i, (_, r) in enumerate(top.head(3).iterrows()):
                ranked_f = sorted(active, key=lambda k: -(r[f"pct_{k}"] if pd.notna(r[f"pct_{k}"]) else -1))[:2]
                tags = "".join(f"<span>{FACTOR_BY_KEY[k]['icon']} {FACTOR_BY_KEY[k]['label']}: {fmt(k, r[f'raw_{k}'])}</span>"
                               for k in ranked_f)
                cards.append(f"""<div class="pod r{i + 1}" style="animation-delay:{i * 0.12}s"><div class="medal">{medals[i]}</div>
<div class="name">{r['county']}</div><div class="st">{r['state']} · population {fmt_pop(r['population'])}</div>
<div class="score">{r['fit']:.1f}<small>/ 100 fit</small></div><div class="tags">{tags}</div></div>""")
            html(f'<div class="podium">{"".join(cards)}</div>')

            if st.button("🎈 Reveal my #1 county", key="reveal"):
                st.balloons()
                best = top.iloc[0]
                html(f"""<div style="background:#FFFFFF !important;color:#111111 !important;border:3px solid #14213D;border-left:10px solid #0B6E4F;border-radius:12px;padding:18px 22px;margin:12px 0;font-size:1.2rem;font-weight:700;box-shadow:0 3px 12px rgba(20,33,61,.12);">
<span style="color:#111111 !important;">🏆 {best['label']} is your best fit, scoring {best['fit']:.1f} out of 100.</span>
</div>""")

            top.insert(0, "Rank", range(1, len(top) + 1))
            show_cols = ["Rank", "county", "state", "fit", "population"] + [f"raw_{k}" for k in KEYS if k != "family" or family_set]
            view = top[show_cols].rename(columns={"county": "County", "state": "State", "fit": "Fit score (0-100)",
                                                  "population": "Population (2024)", **headers()})
            cfg = {
                "Fit score (0-100)": st.column_config.ProgressColumn("Fit score (0-100)", min_value=0, max_value=100, format="%.1f"),
                "Population (2024)": st.column_config.NumberColumn(format="%d"),
                FACTOR_BY_KEY["afford"]["column"]: st.column_config.NumberColumn(format="%.1f"),
                FACTOR_BY_KEY["salary"]["column"]: st.column_config.NumberColumn(format="$%d"),
                FACTOR_BY_KEY["rent"]["column"]: st.column_config.NumberColumn(format="$%d"),
                FACTOR_BY_KEY["jobs"]["column"]: st.column_config.NumberColumn(format="%+.1f"),
                FACTOR_BY_KEY["weather"]["column"]: st.column_config.NumberColumn(format="%d"),
                FACTOR_BY_KEY["pace"]["column"]: st.column_config.NumberColumn(format="%d"),
                FACTOR_BY_KEY["disasters"]["column"]: st.column_config.NumberColumn(format="%d"),
                FACTOR_BY_KEY["family"]["column"]: st.column_config.NumberColumn(format="%d"),
            }
            st.dataframe(view, hide_index=True, **STRETCH, column_config=cfg,
                         height=min(740, 38 * (len(view) + 1) + 3))
            left_out = N_COUNTIES - n_scored
            hidden = n_scored - len(pool)
            st.caption(f"{len(pool):,} counties match your filters; the top {len(top)} are listed. "
                       f"{left_out:,} of {N_COUNTIES:,} counties have no score because a factor you weighted is blank for them, "
                       f"and {hidden:,} scored counties are hidden by your size/state filters.")
            dl = pool.rename(columns={"label": "County", "fit": "Fit score (0-100)", **headers()})
            dl = dl[["County", "Fit score (0-100)"] + list(headers().values())]
            st.download_button("⬇️ Download the full ranking (CSV)", dl.to_csv(index=False).encode(),
                               file_name="hometown_ledger_ranking.csv", mime="text/csv")

            with st.expander("💎 Hidden gems - best-scoring counties under 250,000 people"):
                gems = res[res["fit"].notna() & (res["population"] < 250000)] \
                    .sort_values("fit", ascending=False).head(8)
                g = gems[["label", "population", "fit"]].rename(columns={"label": "County", "population": "Population (2024)",
                                                                         "fit": "Fit score (0-100)"})
                st.dataframe(g, hide_index=True, **STRETCH,
                             column_config={"Fit score (0-100)": st.column_config.NumberColumn(format="%.1f"),
                                            "Population (2024)": st.column_config.NumberColumn(format="%d")})

# ----------------------------------------------------------------------------- tab 3: comparison
with tab3:
    st.subheader("Two counties, side by side")
    scored_pool = res[res["fit"].notna()].sort_values("fit", ascending=False)
    if "cmp_a" not in st.session_state:
        if len(scored_pool) >= 2:
            st.session_state["cmp_a"], st.session_state["cmp_b"] = scored_pool.iloc[0]["fips"], scored_pool.iloc[1]["fips"]
        else:
            st.session_state["cmp_a"], st.session_state["cmp_b"] = "05007", "05143"
    ca, cb = st.columns(2)
    a_f = ca.selectbox("County A", FIPS_BY_LABEL_ORDER, key="cmp_a", format_func=lambda f: LABEL[f])
    b_f = cb.selectbox("County B", FIPS_BY_LABEL_ORDER, key="cmp_b", format_func=lambda f: LABEL[f])

    if a_f == b_f:
        st.info("Pick two different counties to compare.")
    else:
        A = res.loc[res["fips"] == a_f].iloc[0]
        B = res.loc[res["fips"] == b_f].iloc[0]
        rows, wins_a, wins_b, used = [], 0, 0, []
        for f in FACTORS:
            k = f["key"]
            if k == "family" and not family_set:
                continue
            pa, pb = A[f"pct_{k}"], B[f"pct_{k}"]
            win = None
            if pd.notna(pa) and pd.notna(pb) and abs(pa - pb) > 1e-9:
                win = "a" if pa > pb else "b"
                if weights[k] > 0:
                    wins_a += win == "a"
                    wins_b += win == "b"
            if pd.notna(pa) and pd.notna(pb):
                used.append(k)

            def cell(r, p, side):
                sc = "—" if pd.isna(p) else f"score {p:.0f} / 100"
                cls = "num win" if win == side else "num"
                return f'<td class="{cls}">{"✓ " if win == side else ""}{fmt(k, r[f"raw_{k}"])}<span class="sub">{sc}</span></td>'

            rows.append(f"""<tr><td><b>{f['icon']} {f['label']}</b><span class="sub">{f['column']} · {f['better'].lower()}</span></td>
<td class="num">{weights[k] * 100:.0f}%</td>{cell(A, pa, 'a')}{cell(B, pb, 'b')}</tr>""")

        def fitcell(r, other):
            if pd.isna(r["fit"]):
                return '<td class="num">no score<span class="sub">a weighted factor is blank</span></td>'
            win = pd.notna(other["fit"]) and r["fit"] > other["fit"]
            return (f'<td class="{"num win" if win else "num"}">{"✓ " if win else ""}{r["fit"]:.1f}'
                    f'<span class="sub">#{r["overall_rank"]:,.0f} of {n_scored:,} scored counties</span></td>')

        if has_weights:
            rows.append(f"""<tr><td><b>🏁 Fit score</b><span class="sub">weighted average of the scores above (0-100)</span></td>
<td class="num">100%</td>{fitcell(A, B)}{fitcell(B, A)}</tr>""")
        pop_row = f"""<tr><td><b>👥 Population</b><span class="sub">2024 estimate (for context, not scored)</span></td><td class="num">–</td>
<td class="num">{fmt_pop(A['population'])}</td><td class="num">{fmt_pop(B['population'])}</td></tr>"""
        html(f"""<table class="cmp"><thead><tr><th>Factor</th><th>Your weight</th><th>{A['label']}</th><th>{B['label']}</th></tr></thead>
<tbody>{"".join(rows)}{pop_row}</tbody></table>""")

        if pd.notna(A["lat"]) and pd.notna(B["lat"]):
            miles = engine.haversine_miles(A["lat"], A["lon"], B["lat"], B["lon"])
            st.caption(f"The two county centers are about {miles:,.0f} miles apart (straight line). "
                       "A ✓ marks the county with the better score on that factor.")
        if has_weights and pd.notna(A["fit"]) and pd.notna(B["fit"]):
            lead, lag = (A, B) if A["fit"] >= B["fit"] else (B, A)
            wl = max(wins_a, wins_b)
            html(f'<div class="callout good"><b>{lead["label"]}</b> fits you better: {lead["fit"]:.1f} vs {lag["fit"]:.1f}. '
                 f'It wins {wl} of the {len(active)} factors you weighted.</div>')

        if len(used) >= 3:
            factor_labels = [f"{FACTOR_BY_KEY[k]['icon']} {FACTOR_BY_KEY[k]['label']}" for k in used]
            fig = go.Figure()
            for county, color in ((A, style.EMERALD), (B, style.CORAL)):
                vals = [county[f"pct_{k}"] for k in used]
                fig.add_trace(go.Bar(
                    y=factor_labels, x=vals, orientation="h", name=county["label"],
                    marker_color=color, text=[f"{v:.0f}" for v in vals],
                    textposition="auto", insidetextfont=dict(color="#FFFFFF"),
                    hovertemplate="%{y}<br>%{x:.1f} / 100<extra>" + county["label"] + "</extra>"
                ))
            fig.update_layout(
                title=dict(text="Factor scores by county (0 = lowest, 100 = highest)", font=dict(color="#14213D", size=17)),
                barmode="group", height=max(390, 58 * len(used) + 120),
                margin=dict(t=65, b=35, l=12, r=25),
                xaxis=dict(range=[0, 105], title=dict(text="Factor score (0–100)", font=dict(color="#14213D")),
                           tickfont=dict(color="#14213D"), gridcolor="#E6DCC3", zeroline=False),
                yaxis=dict(autorange="reversed", tickfont=dict(color="#14213D", size=13), gridcolor="rgba(0,0,0,0)"),
                legend=dict(orientation="h", y=1.08, x=0, font=dict(color="#14213D", size=12)),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFEFA",
                font=dict(family="DM Sans", color="#14213D", size=13)
            )
            st.plotly_chart(fig, **STRETCH)

# ----------------------------------------------------------------------------- tab 4: charts
with tab4:
    st.subheader("Charts")
    if not has_weights:
        st.warning("Spend some chips on **1 · Your priorities** first - the charts show your ranking.")
    else:
        scored = res[res["fit"].notna()]
        st.markdown("##### Map: fit score by county")
        if st.toggle("Draw the map (takes a moment)", value=True):
            shapes = load_shapes()
            fm = go.Figure()
            fm.add_trace(go.Choropleth(geojson=shapes, locations=df["fips"], z=np.zeros(len(df)), showscale=False,
                                       colorscale=[[0, "#E9E1CB"], [1, "#E9E1CB"]], marker_line_width=0, hoverinfo="skip"))
            fm.add_trace(go.Choropleth(geojson=shapes, locations=scored["fips"], z=scored["fit"], zmin=0, zmax=100,
                                       text=scored["label"], marker_line_width=0.3, marker_line_color="#FBF7EE",
                                       hovertemplate="%{text}<br>Fit score %{z:.1f}<extra></extra>",
                                       colorscale=["#F6E7C1", "#E0A526", "#7DB48C", "#0B6E4F", "#0A3D5C"],
                                       colorbar=dict(title=dict(text="Fit score<br>(0-100)", font=dict(color="#14213D")), thickness=14, len=0.7, tickfont=dict(color="#14213D"))))
            fm.update_geos(scope="usa", bgcolor="rgba(0,0,0,0)", showlakes=False)
            fm.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=520, paper_bgcolor="rgba(0,0,0,0)",
                             font=dict(family="DM Sans", color="#14213D", size=13))
            st.plotly_chart(fm, **STRETCH)
            st.caption(f"{len(scored):,} scored counties are colored. Tan = a county in the table with no score "
                       "(a weighted factor is blank) or a county that is not in the table.")

        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown("##### Why the top 10 rank where they do")
            pool_c = scored.sort_values("fit", ascending=False).head(10)
            fb = go.Figure()
            for k in active:
                fb.add_trace(go.Bar(y=pool_c["label"], x=pool_c[f"con_{k}"], orientation="h", marker_color=COLORS[k],
                                    name=f"{FACTOR_BY_KEY[k]['icon']} {FACTOR_BY_KEY[k]['label']}",
                                    hovertemplate="%{y}<br>%{x:.1f} points<extra>" + FACTOR_BY_KEY[k]["label"] + "</extra>"))
            fb.update_layout(barmode="stack", height=430, margin=dict(l=10, r=10, t=10, b=10),
                             yaxis=dict(autorange="reversed", title="", tickfont=dict(color="#14213D"), gridcolor="#E6DCC3"),
                             xaxis=dict(title=dict(text="Fit score points (weight × factor score); the stack adds up to the fit score", font=dict(color="#14213D")), tickfont=dict(color="#14213D"), gridcolor="#E6DCC3"),
                             legend=dict(orientation="h", y=-0.25), paper_bgcolor="rgba(0,0,0,0)",
                             plot_bgcolor="#FFFEFA", font=dict(family="DM Sans", color="#14213D", size=13))
            st.plotly_chart(fb, **STRETCH)
            st.caption("Each colored piece is how many of the 100 possible points that factor earned.")
        with c2:
            st.markdown("##### How fit scores are spread")
            fh = px.histogram(scored, x="fit", nbins=40, color_discrete_sequence=[style.EMERALD],
                              labels={"fit": "Fit score (0-100)"})
            top10_cut = scored["fit"].nlargest(10).min()
            fh.add_vline(x=top10_cut, line_dash="dash", line_color=style.CORAL,
                         annotation_text="top-10 cutoff", annotation_position="top left")
            fh.update_layout(height=430, margin=dict(l=10, r=10, t=30, b=10), yaxis_title="Number of counties",
                             xaxis_title="Fit score (0-100)", bargap=0.05, paper_bgcolor="rgba(0,0,0,0)",
                             xaxis=dict(tickfont=dict(color="#14213D"), title=dict(font=dict(color="#14213D")), gridcolor="#E6DCC3"),
                             yaxis=dict(tickfont=dict(color="#14213D"), title=dict(font=dict(color="#14213D")), gridcolor="#E6DCC3"),
                             plot_bgcolor="#FFFEFA", font=dict(family="DM Sans", color="#14213D", size=13))
            st.plotly_chart(fh, **STRETCH)
            st.caption("Each bar counts counties in a 2.5-point slice of the fit score.")

        st.markdown("##### Explore any two factors")
        usable = [k for k in KEYS if raw[k].notna().any()]
        s1, s2 = st.columns(2)
        kx = s1.selectbox("Horizontal axis", usable, index=usable.index("rent"),
                          format_func=lambda k: FACTOR_BY_KEY[k]["column"])
        ky = s2.selectbox("Vertical axis", usable, index=usable.index("salary"),
                          format_func=lambda k: FACTOR_BY_KEY[k]["column"])
        sc = scored.dropna(subset=[f"raw_{kx}", f"raw_{ky}"])
        fs = px.scatter(sc, x=f"raw_{kx}", y=f"raw_{ky}", color="fit", size=np.sqrt(sc["population"].fillna(sc["population"].median())), size_max=22,
                        hover_name="label", color_continuous_scale=["#F6E7C1", "#E0A526", "#0B6E4F", "#0A3D5C"],
                        range_color=(0, 100),
                        labels={f"raw_{kx}": FACTOR_BY_KEY[kx]["column"], f"raw_{ky}": FACTOR_BY_KEY[ky]["column"],
                                "fit": "Fit score"},
                        log_x=(kx == "pace"), log_y=(ky == "pace"))
        fs.update_traces(marker=dict(line=dict(width=0.4, color="#14213D"), opacity=0.8))
        fs.update_layout(height=470, margin=dict(l=10, r=10, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)",
                         plot_bgcolor="rgba(255,255,255,.55)", font=dict(family="DM Sans", color="#14213D", size=13))
        st.plotly_chart(fs, **STRETCH)
        st.caption("Each dot is a scored county; bigger dot = more people; color = your fit score.")

# ----------------------------------------------------------------------------- tab 5: methodology
with tab5:
    st.header("How this works")
    st.markdown("""
**The idea.** You tell the site what matters; it turns your answers into weights; every county gets a 0-100 score on
each factor; the **fit score** is the weighted average of those scores. Counties are then ranked by fit score.
""")

    st.markdown("### 1. The data and where each number comes from")
    src = pd.DataFrame([{
        "Factor": f"{f['icon']} {f['label']}", "What it measures": f["what"], "Better when": f["better"].replace(" is better", "").lower(),
        "Source": f["source"], "Date": f["date"]} for f in FACTORS])
    st.dataframe(src, hide_index=True, **STRETCH)
    st.markdown("""
- **Base county table.** The course county table: one row per county for 795 U.S. metro counties, keyed by the 5-digit county code
  (FIPS), read as text so codes such as `05007` keep their leading zero. It supplies *Home affordability* and *Salary power*.
  Its salary and cost-of-living values are state-level teaching values, so every county in a state shares them.
- **Five more sources, each joined to the table by county code** (`build_data.py` prints how many counties matched each one):
  Zillow rent, USDA ERS employment, NOAA temperatures, Census population (for density), and OpenFEMA disaster declarations.
- **Sixth source: Census county boundaries.** `build_data.py` computes each county's center point from its boundary and joins it
  by county code. That gives *Family nearby* and the map.
""")

    st.markdown("### 2. From your answers to weights")
    st.markdown("""
You spend **chips** on each factor (0-100 each). The weight is the share of all chips you spent:
`weight = chips for the factor ÷ total chips spent`. Weights therefore always add to 100%, whether you spend 60 chips or 140.
*Family nearby* only counts once you choose a family county; until then its weight is 0.
""")
    wt = pd.DataFrame([{"Factor": f"{f['icon']} {f['label']}", "Chips": pts[f["key"]],
                        "Weight": f"{weights[f['key']] * 100:.1f}%"} for f in FACTORS])
    wt.loc[len(wt)] = ["Total", spent, "100.0%" if has_weights else "0.0%"]
    st.caption("Your current weights (these update as you move the sliders):")
    st.dataframe(wt, hide_index=True, **STRETCH)

    st.markdown("### 3. The factor score (0 to 100)")
    st.markdown("""
For each factor, every county that has a value is put in order from worst to best (using the direction in the table above).
The **best county scores 100, the worst scores 0**, and the others sit in between by rank (a percentile score):
`score = 100 × (rank − 1) ÷ (counties with a value − 1)`; tied counties share their average rank.

- *Home affordability*, *Rent* and *Calm skies*: a lower number is better. *Family nearby*: a shorter distance is better.
- *Comfortable weather*: a month counts when its average temperature is inside your range; more such months is better.
- *Pace of life*: counties are ordered by how close their density is to your preferred density, measured on a log scale.
""")

    st.markdown("### 4. The fit score")
    st.markdown("`fit score = Σ (weight × factor score)` over the factors with a weight above zero. It is between 0 and 100.")
    if has_weights and n_scored:
        best = res.loc[res["fit"].idxmax()]
        ex = pd.DataFrame([{"Factor": f"{FACTOR_BY_KEY[k]['icon']} {FACTOR_BY_KEY[k]['label']}",
                            "Value": fmt(k, best[f"raw_{k}"]), "Factor score": round(best[f"pct_{k}"], 1),
                            "Weight": f"{weights[k] * 100:.1f}%", "Points (weight × score)": round(best[f"con_{k}"], 2)}
                           for k in active])
        st.caption(f"Worked example with your current answers: the best-scoring county overall is {best['label']}.")
        st.dataframe(ex, hide_index=True, **STRETCH)
        st.markdown(f"Points add up to **{best['fit']:.2f}**, which is its fit score (the rounded rows above can look 0.01 off).")

    st.markdown("### 5. Data checks")
    chk = pd.DataFrame([{"Factor": f"{f['icon']} {f['label']}", "Counties with a value": int(raw[f["key"]].notna().sum()),
                         "Counties left blank": int(raw[f["key"]].isna().sum())}
                        for f in FACTORS if f["key"] != "family" or family_set])
    st.dataframe(chk, hide_index=True, **STRETCH)
    n_geo = int(df["lat"].notna().sum())
    st.markdown(f"""
- **Join by county code:** {n_geo:,} of {N_COUNTIES:,} counties received a center point from the boundary file.
  The rest are {', '.join(df.loc[df['lat'].isna(), 'label'])}.
- **Counties with a score right now:** {n_scored:,} of {N_COUNTIES:,}.
""")
    b = res.loc[res["fips"] == "05007"].iloc[0]
    st.markdown(f"""
- **Spot check - Benton County, AR (05007):** {fmt('afford', b['raw_afford'])} of salary to buy a home,
  adjusted salary {fmt('salary', b['raw_salary'])}, rent {fmt('rent', b['raw_rent'])},
  employment change {fmt('jobs', b['raw_jobs'])}, density {fmt('pace', b['raw_pace'])},
  {fmt('disasters', b['raw_disasters'])} disaster declarations, and
  {fmt('weather', b['raw_weather'])} comfortable months with your current temperature range.
""")

    st.markdown("### 6. Caveats - read before you move")
    st.markdown("""
- **Counties are left out when a value is blank.** If a factor you gave chips to is blank for a county, that county gets no
  fit score instead of a guess. For example 13 counties have no Zillow rent and 8 have no 2024 population (Connecticut's
  old counties were replaced by planning regions in the Census estimates). The Ranking tab shows how many counties are left out.
  The size filter on that tab only hides smaller counties from the list; it never changes a score.
- **Only 795 metro counties are scored**, the ones in the course table. Rural counties are not in the ranking at all.
- **Scores are relative.** A score of 100 means "best of the counties compared", not "perfect". Adding or removing counties shifts the scores.
- **Salary power and Home affordability use teaching values.** The finance salary and cost of living are one number per state,
  not county statistics, so counties in the same state tie on salary. They are not official statistics.
- **Dates differ by source.** Rent is August 2026, home values run to December 2025, jobs compare 2018 with 2023, the
  temperature table was compiled in 2020, and disaster counts cover 2015-2025. Family distance is straight-line between county
  center points, not driving time. Weather uses monthly averages only: nothing about humidity, snow or storms.
- **Disaster counts** only count county-level declarations; a county with none shows 0. Statewide declarations are not counted
  against any county, and a county that is larger or coastal can collect more declarations without being riskier.
- **Percentile scores ignore how big the gaps are.** The 2nd and 3rd counties may differ a lot in rent, or hardly at all; the score only knows the order.
- This is a classroom tool for exploring trade-offs, not financial or relocation advice.
""")
    st.caption("Built with Streamlit, pandas and Plotly. Code and data: see the public GitHub repository linked from the course submission.")
