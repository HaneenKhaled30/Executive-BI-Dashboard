"""Executive BI Dashboard - Online Retail (UCI).

Run with:  streamlit run app.py

Layout / data / statistics live here; all visual styling (palette, CSS, HTML
components, shared Plotly look) lives in theme.py.
"""
from __future__ import annotations

import html
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import statsmodels.api as sm
import streamlit as st

import theme
from clean_data import CLEAN_PATH, RAW_PATH, clean_raw_data

# --------------------------------------------------------------------------
# Page + theme
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="Executive BI Dashboard | Online Retail",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(theme.CSS, unsafe_allow_html=True)


def html_block(markup: str, target=st) -> None:
    """Render a block of trusted, theme-generated HTML."""
    target.markdown(markup, unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Data loading (cached)
# --------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading data...")
def load_data() -> pd.DataFrame:
    """Load the cleaned CSV; rebuild it from the raw Excel file if it is missing."""
    if Path(CLEAN_PATH).exists():
        df = pd.read_csv(
            CLEAN_PATH,
            parse_dates=["InvoiceDate"],
            dtype={"InvoiceNo": "string", "StockCode": "string", "CustomerID": "string"},
        )
    elif Path(RAW_PATH).exists():
        df, _ = clean_raw_data(pd.read_excel(RAW_PATH))
    else:
        raise FileNotFoundError(
            "Neither data/cleaned_retail.csv nor data/Online Retail.xlsx was found."
        )
    df["Month"] = df["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
    df["Country"] = df["Country"].astype("category")
    return df


@st.cache_data
def product_options(df: pd.DataFrame) -> list[str]:
    """Product names ordered by net revenue (best sellers first)."""
    return df.groupby("Description")["Revenue"].sum().sort_values(ascending=False).index.tolist()


# --------------------------------------------------------------------------
# Metrics helpers
# --------------------------------------------------------------------------
def compute_kpis(df: pd.DataFrame) -> dict:
    """KPIs from one filtered frame. Orders/customers/AOV use sales rows only."""
    sales = df[df["TransactionType"] == "Sale"]
    returns = df[df["TransactionType"] == "Return"]
    orders = sales["InvoiceNo"].nunique()
    gross = sales["Revenue"].sum()
    return {
        "net_revenue": df["Revenue"].sum(),
        "gross_sales": gross,
        "returns": -returns["Revenue"].sum(),
        "orders": orders,
        "customers": sales["CustomerID"].dropna().nunique(),
        "units": df["Quantity"].sum(),
        "aov": gross / orders if orders else np.nan,
    }


def pct_change(current: float, previous: float) -> float | None:
    if previous is None or pd.isna(previous) or previous == 0 or pd.isna(current):
        return None
    return (current - previous) / abs(previous) * 100


def fmt_money(x: float) -> str:
    if pd.isna(x):
        return "n/a"
    if abs(x) >= 1e6:
        return f"£{x / 1e6:,.2f}M"
    if abs(x) >= 1e3:
        return f"£{x / 1e3:,.1f}K"
    return f"£{x:,.0f}"


def partial_months(months: pd.Series, start: pd.Timestamp, end: pd.Timestamp) -> set:
    """Months only partly covered by the selected date range."""
    flagged = set()
    for m in months:
        m_end = m + pd.offsets.MonthEnd(0)
        if m < start.normalize() or m_end > end.normalize():
            flagged.add(m)
    return flagged


# --------------------------------------------------------------------------
# Insights (all computed from the filtered data)
# --------------------------------------------------------------------------
def _insight(icon: str, tone: str, label: str, headline: str, detail: str, warn: bool = False) -> dict:
    return {"icon": icon, "tone": tone, "label": label, "headline": headline,
            "detail": detail, "warn": warn}


def build_insights(df: pd.DataFrame, monthly: pd.DataFrame, partial: set) -> list[dict]:
    """Return insight items (icon, tone, label, headline, detail, warn).

    headline / detail are HTML-safe strings; names coming from the data are escaped.
    """
    out: list[dict] = []
    total = df["Revenue"].sum()
    if total <= 0:
        return [_insight("clock", "amber", "Heads up", "No positive revenue",
                         "Net revenue for this selection is zero or negative.", True)]

    by_country = df.groupby("Country", observed=True)["Revenue"].sum().sort_values(ascending=False)
    top_c = by_country.index[0]
    out.append(_insight("globe", "cyan", "Top Market", html.escape(str(top_c)),
                        f"Generates {fmt_money(by_country.iloc[0])} · "
                        f"{by_country.iloc[0] / total:.0%} of net revenue"))

    by_prod = df.groupby("Description")["Revenue"].sum().sort_values(ascending=False)
    out.append(_insight("package", "blue", "Best Product", html.escape(by_prod.index[0].title()),
                        f"{fmt_money(by_prod.iloc[0])} · {by_prod.iloc[0] / total:.1%} of net revenue"))
    top10_share = by_prod.head(10).sum() / total
    out.append(_insight("pie", "purple", "Revenue Concentration", f"{top10_share:.0%}",
                        f"of net revenue comes from the top 10 products, "
                        f"across {len(by_prod):,} products sold"))

    # Month-over-month and trend use complete months only
    full = monthly[~monthly["Month"].isin(partial)].reset_index(drop=True)
    if len(full) >= 2:
        last, prev = full.iloc[-1], full.iloc[-2]
        chg = pct_change(last["Revenue"], prev["Revenue"])
        if chg is not None:
            tone = "green" if chg > 0 else "coral" if chg < 0 else "blue"
            out.append(_insight("bars", tone, "Latest Complete Month", fmt_money(last["Revenue"]),
                                f"{last['Month']:%b %Y} revenue, {chg:+.1f}% vs {prev['Month']:%b %Y}"))
        peak = full.loc[full["Revenue"].idxmax()]
        out.append(_insight("calendar", "amber", "Peak Month", f"{peak['Month']:%b %Y}",
                            f"Highest complete month at {fmt_money(peak['Revenue'])}"))
    if len(full) >= 4:
        # OLS slope of revenue on month index (statsmodels)
        x = sm.add_constant(np.arange(len(full)))
        fit = sm.OLS(full["Revenue"].to_numpy(), x).fit()
        slope, p = fit.params[1], fit.pvalues[1]
        sig = "statistically significant" if p < 0.05 else "not statistically significant"
        direction = "growing" if slope > 0 else "declining"
        out.append(_insight("trend", "green" if slope > 0 else "coral", "Revenue Trend",
                            f"{'+' if slope > 0 else '−'}{fmt_money(abs(slope))}/month",
                            f"Revenue is {direction} across {len(full)} complete months "
                            f"(OLS, p={p:.3f}, {sig})"))
    if partial:
        names = ", ".join(f"{m:%b %Y}" for m in sorted(partial))
        out.append(_insight("clock", "amber", "Partial Month(s)", names,
                            "Excluded from trend and month-over-month insights", True))

    kp = compute_kpis(df)
    if kp["gross_sales"] > 0:
        rate = kp["returns"] / kp["gross_sales"]
        out.append(_insight("undo", "coral", "Returns", fmt_money(kp["returns"]),
                            f"Cancelled invoices · {rate:.1%} of gross sales", rate > 0.05))
    return out


# --------------------------------------------------------------------------
# Load data
# --------------------------------------------------------------------------
try:
    data = load_data()
except Exception as exc:  # show a friendly message instead of a stack trace
    st.error(f"Could not load the dataset: {exc}")
    st.stop()

data_min, data_max = data["InvoiceDate"].min().date(), data["InvoiceDate"].max().date()

# --------------------------------------------------------------------------
# Sidebar filters
# --------------------------------------------------------------------------
with st.sidebar:
    html_block(theme.sidebar_brand())
    date_sel = st.date_input("Date range", value=(data_min, data_max),
                             min_value=data_min, max_value=data_max)
    countries = sorted(data["Country"].cat.categories.tolist())
    country_sel = st.multiselect("Country", countries, placeholder="All countries")
    product_sel = st.multiselect("Product", product_options(data), placeholder="All products",
                                 help="Products are listed by net revenue, best sellers first.")
    st.caption("Leave Country / Product empty to include all.")
    st.divider()
    html_block(theme.sidebar_note(
        "<b>Source:</b> UCI Online Retail dataset, 1 Dec 2010 – 9 Dec 2011.<br><b>Currency:</b> GBP."))

# A date_input range returns a 1-tuple while the user is picking the end date
if not (isinstance(date_sel, tuple) and len(date_sel) == 2):
    html_block(theme.hero())
    st.info("Select both a start and an end date in the sidebar to continue.")
    st.stop()
start_date, end_date = pd.Timestamp(date_sel[0]), pd.Timestamp(date_sel[1])


def apply_filters(df: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    mask = (df["InvoiceDate"] >= start) & (df["InvoiceDate"] < end + pd.Timedelta(days=1))
    if country_sel:
        mask &= df["Country"].isin(country_sel)
    if product_sel:
        mask &= df["Description"].isin(product_sel)
    return df[mask]


filtered = apply_filters(data, start_date, end_date)

# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------
html_block(theme.hero(f"{start_date:%d %b %Y}", f"{end_date:%d %b %Y}", len(filtered)))

if filtered.empty:
    st.warning("No records match the selected filters. Widen the date range or clear the "
               "Country / Product selection.")
    st.stop()

# --------------------------------------------------------------------------
# KPI cards (comparison = immediately preceding window of equal length,
# only shown when the dataset actually covers that window)
# --------------------------------------------------------------------------
kpi = compute_kpis(filtered)
monthly = filtered.groupby("Month", as_index=False)["Revenue"].sum()
partial = partial_months(monthly["Month"], start_date, end_date)

span_days = (end_date - start_date).days + 1
prev_end = start_date - pd.Timedelta(days=1)
prev_start = prev_end - pd.Timedelta(days=span_days - 1)
prev_available = prev_start >= pd.Timestamp(data_min)  # prior window fully inside dataset
prev_kpi = compute_kpis(apply_filters(data, prev_start, prev_end)) if prev_available else None
if prev_kpi is not None and prev_kpi["orders"] == 0:
    prev_kpi = None

# Comparison basis: prior window of equal length if the dataset has it, otherwise
# the latest complete month vs the complete month before it (both inside the selection).
cmp_cur, cmp_prev, delta_label, cmp_note = None, None, "", ""
if prev_kpi:
    cmp_cur, cmp_prev, delta_label = kpi, prev_kpi, "vs prior period"
    cmp_note = (f"Comparison period: {prev_start:%d %b %Y} – {prev_end:%d %b %Y} (same length, "
                "immediately before the selection, same Country/Product filters).")
else:
    complete_months = sorted(m for m in monthly["Month"] if m not in partial)
    if len(complete_months) >= 2:
        m_cur, m_prev = complete_months[-1], complete_months[-2]
        cmp_cur = compute_kpis(filtered[filtered["Month"] == m_cur])
        cmp_prev = compute_kpis(filtered[filtered["Month"] == m_prev])
        delta_label = f"{m_cur:%b} vs {m_prev:%b}"
        cmp_note = (f"No equally long prior window exists in the dataset, so changes compare the latest "
                    f"complete month ({m_cur:%b %Y}) with the month before it ({m_prev:%b %Y}). "
                    "Card values cover the whole selection.")
    else:
        cmp_note = "No comparison available: the selection has fewer than two complete months."


def delta_for(key: str) -> float | None:
    return pct_change(cmp_cur[key], cmp_prev[key]) if cmp_cur else None


ret_rate = kpi["returns"] / kpi["gross_sales"] if kpi["gross_sales"] else 0
# (label, value, delta, sub text, accent tone, icon)
cards = [
    ("Net Revenue", fmt_money(kpi["net_revenue"]), delta_for("net_revenue"),
     f"Gross {fmt_money(kpi['gross_sales'])} − returns {fmt_money(kpi['returns'])} ({ret_rate:.1%})",
     "cyan", "banknote"),
    ("Orders", f"{kpi['orders']:,}", delta_for("orders"), "Unique sales invoices", "blue", "cart"),
    ("Customers", f"{kpi['customers']:,}", delta_for("customers"), "Identified customer IDs only",
     "purple", "users"),
    ("Units Sold (net)", f"{kpi['units']:,.0f}", delta_for("units"), "Sold minus returned",
     "amber", "package"),
    ("Avg Order Value", fmt_money(kpi["aov"]), delta_for("aov"), "Gross sales ÷ orders",
     "green", "tag"),
]
for col, (label, value, delta, sub, tone, icon) in zip(st.columns(5), cards):
    html_block(theme.kpi_card(label, value, delta, sub, delta_label, tone, icon), col)
html_block(theme.note(cmp_note))

# --------------------------------------------------------------------------
# Insights
# --------------------------------------------------------------------------
html_block(theme.section("Automated Insights", "Computed from the current filter selection"))
html_block(theme.insight_grid(build_insights(filtered, monthly, partial)))

# --------------------------------------------------------------------------
# Charts
# --------------------------------------------------------------------------
html_block(theme.section("Interactive Analysis"))
tab_trend, tab_compare, tab_rel = st.tabs(
    ["Revenue Trend", "Country & Product Comparison", "Relationship & Drilldown"])


def hbar(labels, values, scale, hover, customdata=None) -> go.Bar:
    """Horizontal gradient bar with value labels. Pass values largest-last (top of chart)."""
    return go.Bar(
        x=values, y=labels, orientation="h", showlegend=False, customdata=customdata,
        text=[fmt_money(v) for v in values], textposition="outside", cliponaxis=False,
        textfont=dict(color=theme.TEXT, size=12),
        marker=dict(color=values, colorscale=scale, showscale=False, line=dict(width=0)),
        hovertemplate=hover,
    )


with tab_trend:
    monthly["Status"] = np.where(monthly["Month"].isin(partial), "Partial month", "Complete month")
    fig = go.Figure()
    full_m = monthly[monthly["Status"] == "Complete month"]
    # soft glow under the main line (decorative, excluded from legend + hover)
    fig.add_trace(go.Scatter(x=full_m["Month"], y=full_m["Revenue"], mode="lines", showlegend=False,
                             hoverinfo="skip", line=dict(color="rgba(32,214,194,0.16)", width=13)))
    fig.add_trace(go.Scatter(x=full_m["Month"], y=full_m["Revenue"], mode="lines+markers",
                             name="Complete month", line=dict(color=theme.CYAN, width=3.5),
                             marker=dict(color=theme.CYAN, size=9, line=dict(color=theme.CARD, width=2.5)),
                             hovertemplate="%{x|%b %Y}<br>Net revenue: £%{y:,.0f}<extra></extra>"))
    part_m = monthly[monthly["Status"] == "Partial month"]
    if not part_m.empty:
        for m in part_m["Month"]:  # shaded band behind each partial month
            fig.add_shape(type="rect", xref="x", yref="paper", layer="below", line_width=0,
                          x0=(m - pd.Timedelta(days=15)).isoformat(), x1=(m + pd.Timedelta(days=15)).isoformat(),
                          y0=0, y1=1, fillcolor="rgba(244,185,66,0.09)")
            fig.add_annotation(x=m.isoformat(), y=1, xref="x", yref="paper", text="PARTIAL",
                               showarrow=False, yanchor="top", yshift=-6,
                               font=dict(size=10, color=theme.WARN))
        fig.add_trace(go.Scatter(x=part_m["Month"], y=part_m["Revenue"], mode="markers",
                                 name="Partial month",
                                 marker=dict(color=theme.WARN, size=13, symbol="diamond",
                                             line=dict(color=theme.TEXT, width=1.5)),
                                 hovertemplate="%{x|%b %Y} (partial)<br>Net revenue: £%{y:,.0f}<extra></extra>"))
    fig.update_layout(title="Monthly Net Revenue", yaxis_title="Net revenue (£)", xaxis_title=None)
    fig.update_yaxes(tickprefix="£", tickformat=",.0f")
    theme.style_fig(fig, 430)
    fig.update_xaxes(showgrid=False)
    st.plotly_chart(fig, width="stretch")
    if partial:
        html_block(theme.note("Diamond markers (shaded) are months not fully covered by the selected range "
                              "(e.g. the dataset ends on 9 Dec 2011), so they are not comparable."))

with tab_compare:
    c1, c2 = st.columns(2)
    by_country = (filtered.groupby("Country", observed=True)["Revenue"].sum()
                  .sort_values(ascending=False).head(10).reset_index())
    rc = by_country.iloc[::-1]
    fig_c = go.Figure(hbar(rc["Country"].astype(str), rc["Revenue"].tolist(), theme.COUNTRY_SCALE,
                           "%{y}<br>Net revenue: £%{x:,.0f}<extra></extra>"))
    fig_c.update_layout(title="Top 10 Countries by Net Revenue", bargap=0.34)
    fig_c.update_xaxes(tickprefix="£", tickformat=",.0f", title="Net revenue (£)",
                       range=theme.bar_range(rc["Revenue"]))
    fig_c.update_yaxes(title=None)
    c1.plotly_chart(theme.style_fig(fig_c, 450, hovermode="y"), width="stretch")
    if filtered["Country"].nunique() > 1 and by_country["Revenue"].iloc[0] > 0:
        html_block(theme.note("Tip: if one market dominates, use the Country filter to explore the others."), c1)

    by_prod = (filtered.groupby("Description")["Revenue"].sum()
               .sort_values(ascending=False).head(10).reset_index())
    by_prod["Label"] = by_prod["Description"].str.title().str.slice(0, 32)
    rp = by_prod.iloc[::-1]
    fig_p = go.Figure(hbar(rp["Label"], rp["Revenue"].tolist(), theme.PRODUCT_SCALE,
                           "%{customdata}<br>Net revenue: £%{x:,.0f}<extra></extra>",
                           customdata=rp["Description"].tolist()))
    fig_p.update_layout(title="Top 10 Products by Net Revenue", bargap=0.34)
    fig_p.update_xaxes(tickprefix="£", tickformat=",.0f", title="Net revenue (£)",
                       range=theme.bar_range(rp["Revenue"]))
    fig_p.update_yaxes(title=None)
    c2.plotly_chart(theme.style_fig(fig_p, 450, hovermode="y"), width="stretch")

with tab_rel:
    html_block(theme.section("Quantity vs Revenue by product", small=True))
    sales_only = filtered[filtered["TransactionType"] == "Sale"]
    prod = (sales_only.groupby("Description")
            .agg(Quantity=("Quantity", "sum"), Revenue=("Revenue", "sum"),
                 Orders=("InvoiceNo", "nunique"))
            .reset_index())
    prod = prod[(prod["Quantity"] > 0) & (prod["Revenue"] > 0)]
    if len(prod) >= 3:
        prod["AvgPrice"] = prod["Revenue"] / prod["Quantity"]
        fig_s = px.scatter(prod, x="Quantity", y="Revenue", size="Orders", color="AvgPrice",
                           hover_name="Description", log_x=True, log_y=True,
                           color_continuous_scale=theme.SCATTER_SCALE, size_max=22,
                           range_color=(0, float(prod["AvgPrice"].quantile(0.95))),  # cap outliers
                           title="Gross Sales: Units vs Revenue per Product (log scales)",
                           labels={"AvgPrice": "Avg price (£, capped at 95th pct)"})
        fig_s.update_traces(hovertemplate="<b>%{hovertext}</b><br>Units: %{x:,.0f}"
                            "<br>Revenue: £%{y:,.0f}<br>Avg price: £%{marker.color:.2f}<extra></extra>",
                            marker=dict(opacity=0.8, line=dict(width=0.8, color=theme.CARD)))
        fig_s.update_coloraxes(colorbar=dict(thickness=10, len=0.85, outlinewidth=0,
                                             tickfont=dict(color=theme.MUTED, size=11),
                                             title=dict(font=dict(color=theme.MUTED, size=11))))
        # statsmodels OLS on the log-log relationship
        fit = sm.OLS(np.log(prod["Revenue"]), sm.add_constant(np.log(prod["Quantity"]))).fit()
        xs = np.linspace(prod["Quantity"].min(), prod["Quantity"].max(), 50)
        ys = np.exp(fit.params.iloc[0] + fit.params.iloc[1] * np.log(xs))
        fig_s.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name="OLS fit (log-log)",
                                   line=dict(color=theme.WARN, width=3, dash="dash"), hoverinfo="skip"))
        fig_s.update_xaxes(title="Units sold")
        fig_s.update_yaxes(title="Gross revenue (£)")
        st.plotly_chart(theme.style_fig(fig_s, 500), width="stretch")
        html_block(theme.note(
            f"OLS on log(revenue) ~ log(units): slope = {fit.params.iloc[1]:.2f}, "
            f"R² = {fit.rsquared:.2f}, n = {len(prod):,} products. A slope near 1 means revenue "
            "scales almost proportionally with units; the spread around the line comes from price."))
    else:
        st.info("Not enough products in the current selection for a relationship chart (need at least 3).")

    html_block(theme.section("Product drilldown", "Pick any product in the current selection", small=True))
    options = product_options(filtered)
    chosen = st.selectbox("Choose a product (from the current selection)", options,
                          index=0 if options else None)
    if chosen:
        one = filtered[filtered["Description"] == chosen]
        k = compute_kpis(one)
        d1, d2, d3 = st.columns(3)
        d1.metric("Net revenue", fmt_money(k["net_revenue"]))
        d2.metric("Units (net)", f"{k['units']:,.0f}")
        d3.metric("Orders", f"{k['orders']:,}")
        m1, m2 = st.columns(2)
        pm = one.groupby("Month", as_index=False)["Revenue"].sum()
        fig_m = go.Figure(go.Bar(x=pm["Month"], y=pm["Revenue"], showlegend=False,
                                 marker=dict(color=theme.CYAN, line=dict(width=0)),
                                 hovertemplate="%{x|%b %Y}<br>£%{y:,.0f}<extra></extra>"))
        fig_m.update_layout(title="Monthly net revenue", bargap=0.35)
        fig_m.update_yaxes(tickprefix="£", tickformat=",.0f", title=None)
        fig_m.update_xaxes(title=None)
        m1.plotly_chart(theme.style_fig(fig_m, 340), width="stretch")
        pc = (one.groupby("Country", observed=True)["Revenue"].sum()
              .sort_values(ascending=False).head(8).reset_index())
        rpc = pc.iloc[::-1]
        fig_pc = go.Figure(hbar(rpc["Country"].astype(str), rpc["Revenue"].tolist(), theme.COUNTRY_SCALE,
                                "%{y}<br>£%{x:,.0f}<extra></extra>"))
        fig_pc.update_layout(title="Net revenue by country (top 8)", bargap=0.34)
        fig_pc.update_xaxes(tickprefix="£", tickformat=",.0f", title=None,
                            range=theme.bar_range(rpc["Revenue"]))
        fig_pc.update_yaxes(title=None)
        m2.plotly_chart(theme.style_fig(fig_pc, 340, hovermode="y"), width="stretch")

# --------------------------------------------------------------------------
# Download
# --------------------------------------------------------------------------
st.divider()
export_cols = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
               "UnitPrice", "CustomerID", "Country", "TransactionType", "Revenue"]


@st.cache_data
def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df[export_cols].to_csv(index=False).encode("utf-8")


st.download_button(
    label=f"Download filtered data as CSV ({len(filtered):,} rows)",
    data=to_csv_bytes(filtered),
    file_name=f"retail_filtered_{start_date:%Y%m%d}_{end_date:%Y%m%d}.csv",
    mime="text/csv",
    icon=":material/download:",
)
with st.expander("Preview filtered data"):
    st.dataframe(filtered[export_cols].head(200), width="stretch", hide_index=True)
