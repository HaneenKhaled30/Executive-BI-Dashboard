"""Visual design layer for the Executive BI Dashboard.

Everything that controls how the dashboard *looks* lives here: the colour
palette, the page CSS, small HTML components (hero, KPI card, insight card) and
the shared Plotly styling. No business logic and no Streamlit / Plotly imports,
so the module is trivial to test and can be restyled without touching app.py.
"""
from __future__ import annotations

import html

# --------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------
BG = "#080F1E"          # main background
BG2 = "#101B2D"         # secondary background (sidebar)
CARD = "#17243A"        # card background
CARD_HI = "#1D2D46"     # elevated card background
CYAN = "#20D6C2"        # primary accent
BLUE = "#579BFF"        # secondary accent
PURPLE = "#A78BFA"      # tertiary accent
GOOD = "#20D6A0"        # positive indicators
BAD = "#FF806E"         # negative indicators
WARN = "#F4B942"        # warning indicators
TEXT = "#F1F5FC"        # primary text
MUTED = "#A6B4C8"       # secondary text
BORDER = "#293B55"      # borders

TONES = {"cyan": CYAN, "blue": BLUE, "purple": PURPLE,
         "green": GOOD, "coral": BAD, "amber": WARN}

FONT_STACK = "Inter, 'Segoe UI', system-ui, -apple-system, sans-serif"

# Chart colour scales (low -> high). Countries: blue -> cyan. Products: violet -> purple.
COUNTRY_SCALE = [[0.0, BLUE], [1.0, CYAN]]
PRODUCT_SCALE = [[0.0, "#6D5BC9"], [1.0, PURPLE]]
SCATTER_SCALE = [[0.0, PURPLE], [0.5, BLUE], [1.0, CYAN]]

# --------------------------------------------------------------------------
# Icons (24x24 stroke icons, inline SVG so there is no asset dependency)
# --------------------------------------------------------------------------
_ICONS = {
    "banknote": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2"/><path d="M6 12h.01M18 12h.01"/>',
    "cart": '<circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "package": '<path d="M21 8l-9-5-9 5v8l9 5 9-5V8z"/><path d="M3.3 7L12 12l8.7-5"/><path d="M12 22V12"/>',
    "tag": '<path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><path d="M7 7h.01"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "pie": '<path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "trend": '<path d="M22 7l-8.5 8.5-5-5L2 17"/><path d="M16 7h6v6"/>',
    "undo": '<path d="M9 14L4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "bars": '<path d="M12 20V10M18 20V4M6 20v-4"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
    "sliders": '<path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
}


def svg(name: str, size: int = 18, stroke: float = 2) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{stroke}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_ICONS[name]}</svg>')


# --------------------------------------------------------------------------
# CSS (no blank lines: Markdown ends an HTML block at the first blank line)
# --------------------------------------------------------------------------
_ROOT_VARS = f"""
:root {{
  --bg: {BG}; --bg2: {BG2}; --card: {CARD}; --card-hi: {CARD_HI};
  --cyan: {CYAN}; --blue: {BLUE}; --purple: {PURPLE};
  --good: {GOOD}; --bad: {BAD}; --warn: {WARN};
  --text: {TEXT}; --muted: {MUTED}; --border: {BORDER};
}}
"""

_CSS_BODY = """
/* ---------- Base ---------- */
html, body, .stApp, .stApp p, .stApp label, .stApp input, .stApp button, .stApp textarea, .stApp li,
.stApp h1, .stApp h2, .stApp h3, .stApp h4 { font-family: Inter, 'Segoe UI', system-ui, -apple-system, sans-serif !important; }
.stApp {
  color: var(--text);
  background:
    radial-gradient(1100px 520px at 88% -8%, rgba(87,155,255,.11), transparent 60%),
    radial-gradient(900px 480px at 4% -4%, rgba(32,214,194,.08), transparent 55%),
    var(--bg);
}
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.4rem; padding-bottom: 3rem; max-width: 1440px; }
hr { border-color: var(--border) !important; opacity: .7; }
::selection { background: rgba(32,214,194,.35); }
[data-testid="stCaptionContainer"], .stApp small { color: var(--muted); }
/* ---------- Hero ---------- */
.hero { display: flex; align-items: flex-end; justify-content: space-between; gap: 20px; flex-wrap: wrap; margin: 0 0 1.5rem; }
.hero-eyebrow { display: flex; align-items: center; gap: 10px; color: var(--cyan); font-size: .74rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; }
.hero-eyebrow::before { content: ""; width: 24px; height: 2px; border-radius: 2px; background: linear-gradient(90deg, var(--cyan), var(--blue)); }
.stApp .hero h1 { margin: .4rem 0 0 !important; padding: 0 !important; font-size: 2.4rem !important; font-weight: 800; letter-spacing: -.028em; line-height: 1.1 !important;
  background: linear-gradient(92deg, #F1F5FC 0%, #F1F5FC 48%, #8FE6DC 100%); -webkit-background-clip: text; background-clip: text; color: transparent !important; -webkit-text-fill-color: transparent; }
.hero-chips { display: flex; gap: 8px; flex-wrap: wrap; }
.chip { display: inline-flex; align-items: center; gap: 8px; padding: 7px 13px; background: rgba(23,36,58,.85); border: 1px solid var(--border);
  border-radius: 999px; color: var(--muted); font-size: .78rem; font-weight: 500; }
.chip svg { color: var(--cyan); }
.chip b { color: var(--text); font-weight: 600; }
/* ---------- Section headers & notes ---------- */
.sec { display: flex; align-items: center; gap: 12px; margin: 2rem 0 .95rem; }
.sec .bar { width: 4px; height: 20px; border-radius: 4px; background: linear-gradient(180deg, var(--cyan), var(--blue)); }
.stApp .sec h2 { margin: 0 !important; padding: 0 !important; font-size: 1.2rem !important; font-weight: 700; letter-spacing: -.012em; line-height: 1.3 !important; color: var(--text); }
.sec .sub { color: var(--muted); font-size: .82rem; }
.sec.small { margin: 1.8rem 0 .85rem; }
.stApp .sec.small h2 { font-size: 1.02rem !important; }
.note { display: flex; align-items: flex-start; gap: 9px; margin: 12px 0 2px; padding: 9px 13px; color: var(--muted); font-size: .8rem; line-height: 1.45;
  background: rgba(23,36,58,.55); border: 1px solid var(--border); border-radius: 10px; }
.note svg { flex: 0 0 15px; margin-top: 2px; color: var(--blue); }
/* ---------- KPI cards ---------- */
.kpi { --accent: var(--cyan); position: relative; overflow: hidden; min-height: 176px; padding: 16px 18px 15px;
  background: linear-gradient(160deg, var(--card-hi) 0%, var(--card) 58%);
  border: 1px solid var(--border); border-radius: 14px; box-shadow: 0 4px 14px rgba(0,0,0,.28);
  transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease; }
.kpi::before { content: ""; position: absolute; inset: 0 0 auto 0; height: 3px; background: linear-gradient(90deg, var(--accent), color-mix(in srgb, var(--accent) 12%, transparent)); }
.kpi::after { content: ""; position: absolute; right: -44px; top: -44px; width: 130px; height: 130px; pointer-events: none;
  background: radial-gradient(circle, color-mix(in srgb, var(--accent) 24%, transparent), transparent 70%); }
.kpi:hover { transform: translateY(-4px); border-color: color-mix(in srgb, var(--accent) 55%, var(--border));
  box-shadow: 0 16px 34px rgba(0,0,0,.45), 0 0 0 1px color-mix(in srgb, var(--accent) 22%, transparent); }
.kpi-top { position: relative; z-index: 1; display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.kpi .label { color: var(--muted); font-size: .72rem; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; }
.kpi-ico { display: grid; place-items: center; width: 30px; height: 30px; border-radius: 9px; color: var(--accent);
  background: color-mix(in srgb, var(--accent) 15%, transparent); border: 1px solid color-mix(in srgb, var(--accent) 28%, transparent); }
.kpi .value { position: relative; z-index: 1; margin: 14px 0 9px; color: var(--text); font-size: clamp(1.6rem, 2vw, 2.15rem); font-weight: 800;
  letter-spacing: -.025em; line-height: 1.08; font-variant-numeric: tabular-nums; }
.delta-row { position: relative; z-index: 1; display: flex; align-items: center; flex-wrap: wrap; gap: 4px 8px; }
.pill { display: inline-flex; align-items: center; gap: 5px; padding: 3px 9px; border: 1px solid transparent; border-radius: 999px;
  font-size: .78rem; font-weight: 700; font-variant-numeric: tabular-nums; }
.pill.up { color: var(--good); background: rgba(32,214,160,.13); border-color: rgba(32,214,160,.34); }
.pill.down { color: var(--bad); background: rgba(255,128,110,.13); border-color: rgba(255,128,110,.34); }
.pill.flat { color: var(--muted); background: rgba(166,180,200,.11); border-color: rgba(166,180,200,.25); }
.delta-note { color: var(--muted); font-size: .74rem; }
.kpi .sub { position: relative; z-index: 1; margin-top: 9px; color: var(--muted); font-size: .75rem; line-height: 1.4; }
/* ---------- Insight cards ---------- */
.insight-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 12px; }
.ins { --tone: var(--cyan); display: flex; align-items: flex-start; gap: 14px; padding: 14px 16px; min-width: 0;
  background: linear-gradient(135deg, color-mix(in srgb, var(--tone) 10%, var(--card)) 0%, var(--card) 72%);
  border: 1px solid var(--border); border-left: 3px solid var(--tone); border-radius: 12px; box-shadow: 0 3px 10px rgba(0,0,0,.2);
  transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease; }
.ins:hover { transform: translateY(-2px); border-color: color-mix(in srgb, var(--tone) 50%, var(--border)); border-left-color: var(--tone); box-shadow: 0 10px 24px rgba(0,0,0,.35); }
.ins .ico { flex: 0 0 38px; display: grid; place-items: center; width: 38px; height: 38px; border-radius: 10px; color: var(--tone);
  background: color-mix(in srgb, var(--tone) 15%, transparent); border: 1px solid color-mix(in srgb, var(--tone) 30%, transparent); }
.ins .body { min-width: 0; }
.ins .lbl { display: flex; align-items: center; gap: 8px; color: var(--tone); font-size: .7rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; }
.ins .flag { padding: 1px 7px; border-radius: 999px; color: var(--warn); background: rgba(244,185,66,.14); border: 1px solid rgba(244,185,66,.35);
  font-size: .64rem; letter-spacing: .06em; }
.ins .hd { margin: 4px 0 3px; color: var(--text); font-size: 1.12rem; font-weight: 700; line-height: 1.25; letter-spacing: -.01em; overflow-wrap: anywhere; }
.ins .dt { color: var(--muted); font-size: .82rem; line-height: 1.45; }
/* ---------- Charts ---------- */
[data-testid="stPlotlyChart"] { padding: 8px 6px 4px; background: var(--card); border: 1px solid var(--border); border-radius: 14px;
  box-shadow: 0 4px 16px rgba(0,0,0,.25); transition: border-color .2s ease, box-shadow .2s ease; }
[data-testid="stPlotlyChart"]:hover { border-color: rgba(32,214,194,.38); box-shadow: 0 10px 28px rgba(0,0,0,.36); }
/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid var(--border); }
.stTabs [data-baseweb="tab"] { height: 46px; padding: 0 18px; color: var(--muted); font-size: .92rem; font-weight: 600; background: transparent;
  border-radius: 10px 10px 0 0; transition: color .2s ease, background .2s ease; }
.stTabs [data-baseweb="tab"] p { color: inherit; font-size: inherit; font-weight: inherit; }
.stTabs [data-baseweb="tab"]:hover { color: var(--text); background: rgba(87,155,255,.09); }
.stTabs [data-baseweb="tab"][aria-selected="true"] { color: var(--cyan); background: linear-gradient(180deg, rgba(32,214,194,.12), transparent); }
.stTabs [data-baseweb="tab-highlight"] { height: 3px; border-radius: 3px 3px 0 0; background: linear-gradient(90deg, var(--cyan), var(--blue)); }
.stTabs [data-baseweb="tab-border"] { background: transparent; }
.stTabs [data-baseweb="tab-panel"] { padding-top: 1.3rem; }
/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] { background: linear-gradient(180deg, #101B2D 0%, #0B1526 100%); border-right: 1px solid var(--border); box-shadow: 8px 0 32px rgba(0,0,0,.38); }
[data-testid="stSidebar"] [data-testid="stSidebarHeader"] { padding-bottom: 0; }
.side-brand { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; padding: 2px 0 16px; border-bottom: 1px solid var(--border); }
.side-brand .logo { display: grid; place-items: center; width: 38px; height: 38px; border-radius: 11px; color: #06101F;
  background: linear-gradient(135deg, var(--cyan), var(--blue)); box-shadow: 0 6px 18px rgba(32,214,194,.3); }
.side-brand .t { color: var(--text); font-size: 1.05rem; font-weight: 700; letter-spacing: -.01em; }
.side-brand .s { color: var(--muted); font-size: .76rem; }
.side-note { margin-top: 6px; padding: 11px 13px; color: var(--muted); font-size: .76rem; line-height: 1.5;
  background: rgba(23,36,58,.6); border: 1px solid var(--border); border-radius: 10px; }
.side-note b { color: var(--text); font-weight: 600; }
[data-testid="stWidgetLabel"] p { color: var(--muted); font-size: .72rem; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; }
/* ---------- Inputs (dropdowns, multiselects, date picker) ---------- */
[data-baseweb="select"] > div, [data-baseweb="input"] { min-height: 42px; background: var(--card) !important; border: 1px solid var(--border) !important;
  border-radius: 10px !important; transition: border-color .18s ease, box-shadow .18s ease, background .18s ease; }
[data-baseweb="base-input"] { background: transparent !important; }
[data-baseweb="select"] > div:hover, [data-baseweb="input"]:hover { border-color: rgba(32,214,194,.55) !important; background: var(--card-hi) !important; }
[data-baseweb="select"] > div:focus-within, [data-baseweb="input"]:focus-within { border-color: var(--cyan) !important; box-shadow: 0 0 0 3px rgba(32,214,194,.2) !important; }
[data-baseweb="input"] input, [data-baseweb="select"] input { color: var(--text) !important; }
span[data-baseweb="tag"] { background: rgba(32,214,194,.14) !important; border: 1px solid rgba(32,214,194,.4); border-radius: 8px !important; color: var(--cyan) !important; font-weight: 600; }
span[data-baseweb="tag"] span, span[data-baseweb="tag"] svg { color: var(--cyan) !important; fill: var(--cyan) !important; }
[data-baseweb="popover"] [data-baseweb="menu"], [data-baseweb="popover"] ul, [data-baseweb="calendar"] { background: var(--card-hi) !important; }
[data-baseweb="popover"] > div { border: 1px solid var(--border); border-radius: 12px; box-shadow: 0 18px 42px rgba(0,0,0,.55); }
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"] { background: rgba(32,214,194,.13) !important; }
/* ---------- Metrics (product drilldown) ---------- */
[data-testid="stMetric"] { padding: 14px 18px; background: linear-gradient(160deg, var(--card-hi), var(--card)); border: 1px solid var(--border);
  border-left: 3px solid var(--cyan); border-radius: 12px; box-shadow: 0 3px 12px rgba(0,0,0,.25); transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease; }
[data-testid="stMetric"]:hover { transform: translateY(-2px); border-color: rgba(32,214,194,.45); box-shadow: 0 10px 24px rgba(0,0,0,.35); }
[data-testid="stMetricLabel"] p { color: var(--muted); font-size: .72rem; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; }
[data-testid="stMetricValue"] { color: var(--text); font-size: 1.75rem; font-weight: 800; letter-spacing: -.02em; }
/* ---------- Download, expander, table, alerts ---------- */
[data-testid="stDownloadButton"] button { padding: .6rem 1.3rem; color: #06101F; font-weight: 700; border: none; border-radius: 10px;
  background: linear-gradient(135deg, var(--cyan), var(--blue)); box-shadow: 0 8px 20px rgba(32,214,194,.22);
  transition: transform .2s ease, box-shadow .2s ease, filter .2s ease; }
[data-testid="stDownloadButton"] button p, [data-testid="stDownloadButton"] button span { color: #06101F !important; font-weight: 700; }
[data-testid="stDownloadButton"] button:hover { transform: translateY(-2px); filter: brightness(1.06); box-shadow: 0 12px 28px rgba(32,214,194,.36); }
[data-testid="stDownloadButton"] button:focus-visible { outline: 3px solid rgba(32,214,194,.4); outline-offset: 2px; }
[data-testid="stExpander"] details { background: var(--card); border: 1px solid var(--border) !important; border-radius: 12px; transition: border-color .2s ease; }
[data-testid="stExpander"] details:hover { border-color: rgba(32,214,194,.4) !important; }
[data-testid="stDataFrame"] { border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }
[data-testid="stAlert"] { border: 1px solid var(--border); border-radius: 12px; }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } .kpi:hover, .ins:hover, [data-testid="stMetric"]:hover { transform: none; } }
"""


def _compact(css: str) -> str:
    return "\n".join(line for line in css.splitlines() if line.strip())


CSS = "<style>\n" + _compact(_ROOT_VARS + _CSS_BODY) + "\n</style>"


# --------------------------------------------------------------------------
# HTML components
# --------------------------------------------------------------------------
def hero(start_text: str | None = None, end_text: str | None = None, n_lines: int | None = None) -> str:
    chips = ""
    if start_text and end_text:
        chips += f'<span class="chip">{svg("calendar", 15)}<b>{start_text}</b> – <b>{end_text}</b></span>'
    if n_lines is not None:
        chips += f'<span class="chip">{svg("database", 15)}<b>{n_lines:,}</b> transaction lines</span>'
    return (f'<div class="hero"><div><div class="hero-eyebrow">Online Retail · Executive Overview</div>'
            f'<h1>Executive BI Dashboard</h1></div><div class="hero-chips">{chips}</div></div>')


def section(title: str, sub: str = "", small: bool = False) -> str:
    sub_html = f'<span class="sub">{html.escape(sub)}</span>' if sub else ""
    return (f'<div class="sec{" small" if small else ""}"><span class="bar"></span>'
            f'<h2>{html.escape(title)}</h2>{sub_html}</div>')


def note(text: str) -> str:
    return f'<div class="note">{svg("info", 15)}<span>{html.escape(text)}</span></div>'


def sidebar_brand() -> str:
    return (f'<div class="side-brand"><div class="logo">{svg("sliders", 19)}</div>'
            '<div><div class="t">Filters</div><div class="s">Refine every chart and KPI</div></div></div>')


def sidebar_note(html_body: str) -> str:
    return f'<div class="side-note">{html_body}</div>'


def kpi_card(label: str, value: str, delta: float | None, sub: str,
             delta_label: str = "vs prior period", tone: str = "cyan", icon: str = "banknote") -> str:
    if delta is None:
        delta_html = '<span class="pill flat">No comparison available</span>'
    else:
        cls = "up" if delta > 0.05 else "down" if delta < -0.05 else "flat"
        arrow = "▲" if delta > 0.05 else "▼" if delta < -0.05 else "■"
        delta_html = (f'<span class="pill {cls}">{arrow} {delta:+.1f}%</span>'
                      f'<span class="delta-note">{delta_label}</span>')
    return (f'<div class="kpi" style="--accent:{TONES[tone]}">'
            f'<div class="kpi-top"><span class="label">{label}</span><span class="kpi-ico">{svg(icon, 16)}</span></div>'
            f'<div class="value">{value}</div><div class="delta-row">{delta_html}</div>'
            f'<div class="sub">{sub}</div></div>')


def insight_card(item: dict) -> str:
    """item: icon, tone, label, headline, detail, warn (headline/detail are pre-escaped HTML)."""
    flag = '<span class="flag">Attention</span>' if item.get("warn") else ""
    return (f'<div class="ins" style="--tone:{TONES[item["tone"]]}"><span class="ico">{svg(item["icon"], 19)}</span>'
            f'<div class="body"><div class="lbl">{item["label"]}{flag}</div>'
            f'<div class="hd">{item["headline"]}</div><div class="dt">{item["detail"]}</div></div></div>')


def insight_grid(items: list[dict]) -> str:
    return '<div class="insight-grid">' + "".join(insight_card(i) for i in items) + "</div>"


# --------------------------------------------------------------------------
# Plotly helpers
# --------------------------------------------------------------------------
GRID = "rgba(41,59,85,0.55)"


def style_fig(fig, height: int = 400, hovermode: str = "closest"):
    """Apply the shared dark-executive look to any Plotly figure."""
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT, family=FONT_STACK, size=13), height=height,
        colorway=[CYAN, BLUE, PURPLE, WARN, GOOD, BAD],
        margin=dict(l=14, r=22, t=66, b=16), hovermode=hovermode,
        title=dict(font=dict(size=17, color=TEXT), x=0.02, xanchor="left", y=0.95, yanchor="top"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    bgcolor="rgba(0,0,0,0)", font=dict(color=MUTED, size=12)),
        hoverlabel=dict(bgcolor=CARD_HI, font=dict(color=TEXT, size=13, family=FONT_STACK)),
        modebar=dict(bgcolor="rgba(0,0,0,0)", color=MUTED, activecolor=CYAN),
    )
    axis = dict(gridcolor=GRID, zeroline=False, showline=False,
                tickfont=dict(color=MUTED, size=12), automargin=True)
    fig.update_xaxes(**axis)
    fig.update_yaxes(**axis)
    for ax in (fig.layout.xaxis, fig.layout.yaxis):  # only style titles that actually exist
        if ax.title.text:
            ax.title.font = dict(color=MUTED, size=12)
    return fig


def bar_range(values) -> list[float]:
    """Axis range that leaves room for outside bar labels (also handles negatives)."""
    vals = [float(v) for v in values]
    hi, lo = max(vals + [0.0]), min(vals + [0.0])
    span = (hi - lo) or 1.0
    return [lo - (span * 0.12 if lo < 0 else 0.0), hi + span * 0.24]
