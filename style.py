"""Look and feel: 'Hometown Ledger' - paper-and-ink palette, serif headlines, animated cards."""

INK, EMERALD, GOLD, CORAL, SKY, PAPER = "#14213D", "#0B6E4F", "#E0A526", "#D1495B", "#2E86AB", "#FBF7EE"
FACTOR_COLORS = {
    "afford": "#0B6E4F", "salary": "#7B4B94", "rent": "#2E86AB", "jobs": "#D1495B",
    "weather": "#E0A526", "pace": "#14213D", "disasters": "#6B8E23", "family": "#E07A3F",
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700;9..144,800&family=DM+Sans:wght@400;500;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');
html, body, .stApp, [class*="st-"] { font-family: 'DM Sans', system-ui, sans-serif; }
.stApp { background:
   radial-gradient(1100px 500px at 100% -10%, rgba(11,110,79,.08), transparent 60%),
   radial-gradient(900px 500px at -10% 10%, rgba(224,165,38,.10), transparent 60%), #FBF7EE; }
h1, h2, h3, h4 { font-family: 'Fraunces', Georgia, serif !important; letter-spacing: -0.01em; color: #14213D; }
.block-container { padding-top: 1.4rem; max-width: 1250px; }
code, .mono { font-family: 'IBM Plex Mono', monospace !important; }

/* ---------- hero ---------- */
.hero { position: relative; overflow: hidden; border-radius: 22px; padding: 34px 38px 30px 38px; color: #FBF7EE;
  background: linear-gradient(120deg, #14213D 0%, #0B3B5C 55%, #0B6E4F 100%); box-shadow: 0 14px 40px rgba(20,33,61,.25);
  animation: rise .7s ease both; }
.hero::before { content: ""; position: absolute; inset: -40% -10% auto auto; width: 520px; height: 520px; border-radius: 50%;
  background: radial-gradient(circle, rgba(224,165,38,.45), transparent 65%); animation: drift 9s ease-in-out infinite alternate; }
.hero::after { content: ""; position: absolute; inset: 0; opacity: .08;
  background-image: repeating-linear-gradient(0deg, #fff 0 1px, transparent 1px 34px), repeating-linear-gradient(90deg, #fff 0 1px, transparent 1px 34px); }
.hero > * { position: relative; z-index: 2; }
.hero .eyebrow { font-family: 'IBM Plex Mono', monospace; font-size: 12px; letter-spacing: .22em; text-transform: uppercase; color: #E0A526; }
.hero h1 { color: #FBF7EE !important; font-size: 2.7rem; line-height: 1.08; margin: 8px 0 10px 0; font-weight: 800; }
.hero h1 em { color: #E0A526; font-style: italic; }
.hero p { max-width: 760px; font-size: 1.05rem; opacity: .92; margin: 0 0 16px 0; }
.hero .chips span { display: inline-block; margin: 0 8px 8px 0; padding: 5px 12px; border-radius: 999px; font-size: 13px;
  background: rgba(251,247,238,.12); border: 1px solid rgba(251,247,238,.25); backdrop-filter: blur(4px); }
@keyframes rise { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes drift { from { transform: translate(0,0) scale(1); } to { transform: translate(-60px, 40px) scale(1.15); } }

/* ---------- tabs ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 6px; background: #F1EAD7; padding: 6px; border-radius: 14px; }
.stTabs [data-baseweb="tab"] { border-radius: 10px; padding: 8px 16px; height: auto; font-weight: 600; color: #14213D; }
.stTabs [aria-selected="true"] { background: #14213D !important; color: #FBF7EE !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }

/* ---------- cards ---------- */
.card { background: #fff; border: 1px solid #E6DCC3; border-radius: 16px; padding: 16px 18px; box-shadow: 0 2px 0 #E6DCC3;
  animation: rise .5s ease both; transition: transform .18s ease, box-shadow .18s ease; }
.card:hover { transform: translateY(-3px); box-shadow: 0 10px 24px rgba(20,33,61,.12); }
.podium { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 6px 0 18px 0; }
.pod { position: relative; background: #fff; border: 1px solid #E6DCC3; border-radius: 18px; padding: 18px 18px 14px 18px;
  box-shadow: 0 2px 0 #E6DCC3; animation: rise .6s ease both; transition: transform .18s ease; }
.pod:hover { transform: translateY(-4px); }
.pod.r1 { border: 2px solid #E0A526; background: linear-gradient(180deg, #FFF9E6, #fff 60%); }
.pod .medal { font-size: 28px; }
.pod .name { font-family: 'Fraunces', serif; font-size: 1.35rem; font-weight: 700; line-height: 1.15; margin: 2px 0 0 0; }
.pod .st { color: #6b7280; font-size: 13px; margin-bottom: 8px; }
.pod .score { font-family: 'IBM Plex Mono', monospace; font-size: 2.3rem; font-weight: 600; color: #0B6E4F; line-height: 1; }
.pod .score small { font-size: .9rem; color: #6b7280; margin-left: 4px; }
.pod .tags span { display: inline-block; margin: 8px 6px 0 0; padding: 3px 9px; border-radius: 999px; font-size: 12px; background: #F1EAD7; }
@media (max-width: 800px) { .podium { grid-template-columns: 1fr; } .hero h1 { font-size: 2rem; } }

/* ---------- budget meter and weights ---------- */
.meter { height: 14px; border-radius: 99px; background: #E9E1CB; overflow: hidden; }
.meter > div { height: 100%; border-radius: 99px; transition: width .4s ease; }
.wrow { display: grid; grid-template-columns: 190px 1fr 64px 70px; gap: 10px; align-items: center; margin: 7px 0; font-size: 14px; }
.wbar { height: 12px; background: #E9E1CB; border-radius: 99px; overflow: hidden; }
.wbar > div { height: 100%; border-radius: 99px; }
.wrow .pct { font-family: 'IBM Plex Mono', monospace; font-weight: 600; text-align: right; }
.wrow .chips { font-family: 'IBM Plex Mono', monospace; color: #6b7280; text-align: right; font-size: 12px; }

/* ---------- comparison table ---------- */
table.cmp { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 14.5px; background: #fff; border-radius: 14px; overflow: hidden; border: 1px solid #E6DCC3; }
table.cmp th { background: #14213D; color: #FBF7EE; padding: 10px 12px; text-align: left; font-family: 'Fraunces', serif; font-weight: 600; }
table.cmp td { padding: 9px 12px; border-top: 1px solid #EFE7D2; vertical-align: middle; }
table.cmp td.num { font-family: 'IBM Plex Mono', monospace; }
table.cmp td.win { background: #E6F4EC; font-weight: 700; color: #0B6E4F; }
table.cmp td .sub { display: block; font-size: 11.5px; color: #6b7280; font-weight: 400; }
table.cmp tr:hover td { background: #FFFBEF; }
table.cmp td.win:hover { background: #D6EEDF; }

.callout { border-left: 5px solid #E0A526; background: #FFF7DD; padding: 10px 14px; border-radius: 8px; margin: 8px 0; }
.callout.good { border-color: #0B6E4F; background: #E6F4EC; }
.callout.bad { border-color: #D1495B; background: #FCE8EB; }
.small { font-size: 13px; color: #5b6475; }
.stButton > button { border-radius: 12px; font-weight: 600; border: 1px solid #14213D; transition: transform .12s ease; }
.stButton > button:hover { transform: translateY(-2px); border-color: #0B6E4F; color: #0B6E4F; }
.stDownloadButton > button { border-radius: 12px; font-weight: 600; }
div[data-testid="stMetric"] { background: #fff; border: 1px solid #E6DCC3; border-radius: 14px; padding: 10px 14px; }

/* ---------- readable text across Streamlit's native widgets ---------- */
:root { color-scheme: light; }
.stApp, [data-testid="stAppViewContainer"] {
  color: #14213D !important;
}
.stApp .stMarkdown, .stApp .stMarkdown p, .stApp .stMarkdown li,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stText"], .stApp label,
.stApp [data-testid="stWidgetLabel"], .stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stExpander"] summary,
.stApp [data-testid="stAlert"] {
  color: #14213D !important;
}
.stApp [data-testid="stCaptionContainer"] *,
.stApp small, .stApp .stCaption {
  color: #4B5568 !important;
}
.stApp input, .stApp textarea,
.stApp [data-baseweb="select"] *,
.stApp [data-baseweb="popover"] *,
.stApp [data-baseweb="menu"] *,
.stApp [role="listbox"] *,
.stApp [role="option"] {
  color: #14213D !important;
}
.stApp input::placeholder, .stApp textarea::placeholder {
  color: #687386 !important;
  opacity: 1;
}
.stApp [data-testid="stSlider"] [data-testid="stMarkdownContainer"],
.stApp [data-testid="stSelectSlider"] [data-testid="stMarkdownContainer"] {
  color: #14213D !important;
}
.stApp .stTabs [data-baseweb="tab"] { color: #14213D !important; }
.stApp .stTabs [data-baseweb="tab"][aria-selected="true"] { color: #FBF7EE !important; }
.stApp .hero, .stApp .hero p, .stApp .hero span, .stApp .hero .eyebrow,
.stApp .hero h1, .stApp .hero h1 em { color: #FBF7EE; }
.stApp .hero .eyebrow, .stApp .hero h1 em { color: #E0A526 !important; }


/* ---------- fix labels on tabs and preset buttons ---------- */
/* Streamlit renders tab/button labels inside nested paragraph/span elements,
   so color the descendants as well as the clickable element. */
.stApp div[data-testid="stTabs"] button[data-baseweb="tab"],
.stApp div[data-testid="stTabs"] button[data-baseweb="tab"] *,
.stApp div[data-testid="stTabs"] [role="tab"],
.stApp div[data-testid="stTabs"] [role="tab"] * {
  color: #14213D !important;
}
.stApp div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"],
.stApp div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] *,
.stApp div[data-testid="stTabs"] [role="tab"][aria-selected="true"],
.stApp div[data-testid="stTabs"] [role="tab"][aria-selected="true"] * {
  color: #FBF7EE !important;
}
/* Preset buttons: readable dark text on a light paper surface. */
.stApp [data-testid="stButton"] button,
.stApp [data-testid="stButton"] button *,
.stApp [data-testid="stDownloadButton"] button,
.stApp [data-testid="stDownloadButton"] button * {
  color: #14213D !important;
}
.stApp [data-testid="stButton"] button,
.stApp [data-testid="stDownloadButton"] button {
  background: #F1EAD7 !important;
  border-color: #14213D !important;
}
.stApp [data-testid="stButton"] button:hover,
.stApp [data-testid="stDownloadButton"] button:hover {
  background: #E6DCC3 !important;
  border-color: #0B6E4F !important;
}


/* ---------- family county selector and #1 reveal contrast ---------- */
/* Keep the family-county select control readable in its closed and open states. */
.stApp [data-testid="stSelectbox"] label,
.stApp [data-testid="stSelectbox"] label *,
.stApp [data-testid="stSelectbox"] [data-baseweb="select"],
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] *,
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] input,
.stApp [data-testid="stSelectbox"] [role="combobox"] {
  color: #14213D !important;
  -webkit-text-fill-color: #14213D !important;
}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div {
  background-color: #FFFFFF !important;
}
.stApp [data-baseweb="popover"] [role="option"],
.stApp [data-baseweb="popover"] [role="option"] *,
.stApp [data-baseweb="menu"] li,
.stApp [data-baseweb="menu"] li * {
  color: #14213D !important;
  background-color: #FFFFFF !important;
}
.stApp [data-baseweb="popover"] [role="option"]:hover,
.stApp [data-baseweb="menu"] li:hover {
  background-color: #F1EAD7 !important;
}
/* The Reveal #1 result is rendered as a Streamlit success alert. */
.stApp [data-testid="stAlert"][data-testid="stAlert"],
.stApp [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
.stApp [data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,
.stApp [data-testid="stAlert"] p,
.stApp [data-testid="stAlert"] strong {
  color: #14213D !important;
  -webkit-text-fill-color: #14213D !important;
}
.stApp [data-testid="stAlert"] {
  background-color: #E6F4EC !important;
  border: 1px solid #0B6E4F !important;
}



/* ---------- #1 county reveal: pale success panel with strong text contrast ---------- */
.stApp [data-testid="stAlert"][data-baseweb="notification"] {
  background: #E6F4EC !important;
  border: 1px solid #7DB48C !important;
}
.stApp [data-testid="stAlert"][data-baseweb="notification"] *,
.stApp [data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,
.stApp [data-testid="stAlert"] p,
.stApp [data-testid="stAlert"] strong {
  color: #14213D !important;
  -webkit-text-fill-color: #14213D !important;
  opacity: 1 !important;
}

/* ---------- unified contrast and component states ---------- */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background-color:#FBF7EE !important; color:#14213D !important; }
.stApp p, .stApp li, .stApp label, .stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stWidgetLabel"] *, .stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stMarkdownContainer"] * { color:#14213D; }
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] *,
.stApp small, .stApp .small { color:#536078 !important; }
.stApp input, .stApp textarea, .stApp [data-baseweb="select"] > div,
.stApp [data-baseweb="select"] input, .stApp [data-baseweb="tag"],
.stApp [data-testid="stSelectbox"] [role="combobox"],
.stApp [data-testid="stMultiSelect"] [role="combobox"] {
 color:#14213D !important; -webkit-text-fill-color:#14213D !important; background-color:#FFFFFF !important;
}
.stApp input::placeholder, .stApp textarea::placeholder { color:#687386 !important; opacity:1 !important; }
.stApp [data-baseweb="popover"], .stApp [data-baseweb="menu"],
.stApp [role="listbox"], .stApp [role="option"] { color:#14213D !important; background:#FFFFFF !important; }
.stApp [role="option"] * { color:#14213D !important; }
.stApp [role="option"]:hover, .stApp [role="option"][aria-selected="true"] { background:#F1EAD7 !important; }
.stApp [data-testid="stCheckbox"] label, .stApp [data-testid="stRadio"] label,
.stApp [data-testid="stToggle"] label { color:#14213D !important; }
.stApp [data-testid="stTabs"] [role="tab"] *, .stApp [data-testid="stTabs"] button[data-baseweb="tab"] * { color:#14213D !important; }
.stApp [data-testid="stTabs"] [role="tab"][aria-selected="true"] *,
.stApp [data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] * { color:#FBF7EE !important; }
.stApp [data-testid="stButton"] button, .stApp [data-testid="stDownloadButton"] button {
 background:#F1EAD7 !important; color:#14213D !important; border:1px solid #A99C80 !important;
}
.stApp [data-testid="stButton"] button *, .stApp [data-testid="stDownloadButton"] button * { color:#14213D !important; }
.stApp [data-testid="stButton"] button:hover, .stApp [data-testid="stDownloadButton"] button:hover {
 background:#E6DCC3 !important; border-color:#0B6E4F !important;
}
.stApp [data-testid="stAlert"] { color:#14213D !important; border-radius:12px !important; }
.stApp [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
.stApp [data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,
.stApp [data-testid="stAlert"] p, .stApp [data-testid="stAlert"] strong {
 color:#14213D !important; -webkit-text-fill-color:#14213D !important;
}
.stApp [data-testid="stDataFrame"], .stApp [data-testid="stTable"] { color:#14213D !important; }
.stApp .hero, .stApp .hero p, .stApp .hero span { color:#FBF7EE !important; }
.stApp .hero .eyebrow, .stApp .hero h1 em { color:#E0A526 !important; }
.stApp .hero h1 { color:#FBF7EE !important; }
.stApp .card, .stApp .pod, .stApp .pod .name, .stApp table.cmp td, .stApp .callout { color:#14213D !important; }
.stApp .pod .score { color:#0B6E4F !important; }
.stApp .pod .st, .stApp table.cmp td .sub { color:#536078 !important; }

</style>
"""
