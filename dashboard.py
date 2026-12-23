"""Presentation components for the supply chain dashboard."""
from base64 import b64encode
from datetime import date
from html import escape
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ASSETS = Path(__file__).parent / "assets"
PAGES = ["Overview", "Store Analysis", "Forecasting", "Model Insights"]
BLUE = "#3065f6"
TEAL = "#0aaa95"
PURPLE = "#8861ec"
ICONS = {
    "Overview": '<rect x="3" y="3" width="7" height="7" rx="1.4"/><rect x="14" y="3" width="7" height="7" rx="1.4"/><rect x="3" y="14" width="7" height="7" rx="1.4"/><rect x="14" y="14" width="7" height="7" rx="1.4"/>',
    "Store Analysis": '<path d="M4 12v9h16v-9M2 9l2.5-6h15L22 9a3.3 3.3 0 0 1-6.7 0 3.3 3.3 0 0 1-6.6 0A3.3 3.3 0 0 1 2 9ZM9 21v-6h6v6"/>',
    "Forecasting": '<path d="M2 17 9 10l4 4L22 5m-7 0h7v7"/>',
    "Model Insights": '<path d="M4 20V10m5 10V4m6 16v-7m5 7V7"/>',
    "database": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>',
    "money": '<path d="M12 2v20m5-16H9.5a3 3 0 0 0 0 6h5a3 3 0 0 1 0 6H6"/>',
    "trophy": '<path d="M7 3h10v6a5 5 0 0 1-10 0ZM7 5H3v2q0 5 5 5m9-7h4v2q0 5-5 5m-4 2v3m-5 4h10m-8 0 1-3h4l1 3"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18"/>',
}


def svg_icon(name, color):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20" fill="none" '
        f'stroke="{color}" stroke-linecap="round" stroke-linejoin="round" '
        f'stroke-width="1.8" aria-hidden="true">{ICONS[name]}</svg>'
    )


def icon(name):
    stroke = {
        "money": "#285af4",
        "Forecasting": "#03937b",
        "trophy": "#dd8a09",
        "database": "#b2cdff",
    }.get(name, "#8053df")
    return f'<img alt="" src="{data_uri(svg_icon(name, stroke).encode())}">'


def data_uri(data, mime="image/svg+xml"):
    return f"data:{mime};base64,{b64encode(data).decode()}"


def navigation(df):
    css = (ASSETS / "dashboard.css").read_text()
    css = css.replace(
        "FONT_URL", data_uri((ASSETS / "inter-latin.woff2").read_bytes(), "font/woff2")
    )
    css = css.replace("ART_URL", data_uri((ASSETS / "network.svg").read_bytes()))
    for i, page in enumerate(PAGES, start=1):
        svg = svg_icon(page, "white")
        css += f'.st-key-navigation [role=radiogroup]>:nth-child({i}) {{--nav-icon:url("{data_uri(svg.encode())}")}}'
    st.html(f"<style>{css}</style>")
    with st.sidebar:
        st.html(
            f'<div class="brand"><img alt="" src="{data_uri((ASSETS / "mark.svg").read_bytes())}">SupplyIQ</div>'
        )
        st.html('<div class="nav-caption">Workspace</div>')
        page = st.radio("Navigation", PAGES, label_visibility="collapsed", key="navigation")
        st.html(
            f"""
            <div class="source">
              <span class="database">{icon('database')}</span>
              <div><strong>Walmart dataset</strong>
              <small>{df.Store.nunique()} stores · {df.Date.nunique()} weeks</small></div>
            </div>
        """
        )
    return page


def title(text, caption):
    st.html(f'<div class="page-heading"><h1>{escape(text)}</h1><p>{escape(caption)}</p></div>')


def download(frame):
    st.download_button(
        "Export CSV",
        frame.to_csv(index=False),
        "walmart_processed.csv",
        "text/csv",
        icon=":material/download:",
        type="primary",
        use_container_width=True,
        on_click="ignore",
    )


def report_header(df, text, caption, key):
    """Scope the report and its CSV to the same date selection."""
    first = date.fromisoformat(df.Date.min())
    last = date.fromisoformat(df.Date.max())
    dates = st.session_state.get(key, (first, last))
    left, picker, export = st.columns([5, 2.85, 1.55], vertical_alignment="center")
    with left:
        title(text, caption)
    label = "Select end date"
    if len(dates) == 2:
        label = " – ".join(d.strftime("%b %d, %Y").replace(" 0", " ") for d in dates)
    with picker:
        with st.popover(label, icon=":material/calendar_month:", use_container_width=True):
            st.date_input("Sales period", (first, last), min_value=first, max_value=last, key=key)
            st.button("Reset dates", on_click=st.session_state.update, args=({key: (first, last)},))
    if len(dates) != 2:
        st.info("Select both dates to show sales for this period.")
        st.stop()
    report = df[df.Date.between(*(d.isoformat() for d in dates))]
    if report.empty:
        st.info("No weekly records in this range. Include a Friday or reset the dates.")
        st.stop()
    with export:
        download(report)
    return report


def metrics(items):
    cards = []
    for symbol, color, label, value, detail in items:
        cards.append(
            f"""
          <div class="stat">
            <div class="stat-label"><span class="badge {color}">{icon(symbol)}</span>{label}</div>
            <strong>{value}</strong><small>{detail}</small>
          </div>"""
        )
    st.html(f'<div class="stats">{"".join(cards)}</div>')


def section(text, caption=""):
    note = f"<p>{escape(caption)}</p>" if caption else ""
    st.html(f'<div class="section"><h2>{escape(text)}</h2>{note}</div>')


def trend(series):
    with st.container(border=True, key="trend"):
        left, right = st.columns([3, 2], vertical_alignment="center")
        with left:
            section("Sales trend")
        with right:
            interval = st.radio(
                "Sales interval",
                ["Weekly", "Monthly"],
                horizontal=True,
                label_visibility="collapsed",
                key="interval",
            )
        sales = series.copy()
        sales.index = pd.to_datetime(sales.index)
        monthly = interval == "Monthly"
        if monthly:
            sales = sales.resample("MS").sum()
        mean = sales.mean()
        st.html(
            f"""
          <div class="legend"><span>{interval} sales</span>
          <span>Average <b>${mean:,.0f}</b></span></div>"""
        )
        draw_trend(sales, monthly)


def draw_trend(sales, monthly):
    data = sales.rename("Sales").rename_axis("Date").reset_index()
    low, high = sales.min(), sales.max()
    pad = max((high - low) * 0.1, high * 0.04)
    x = alt.X(
        "Date:T",
        axis=alt.Axis(
            format="%b %Y" if monthly or len(sales) > 40 else "%b %d",
            tickCount=min(9, len(sales)),
            labelOverlap="greedy",
            labelSeparation=15,
            grid=False,
        ),
        scale=alt.Scale(nice=False),
    )
    y = alt.Y(
        "Sales:Q",
        scale=alt.Scale(domain=[max(0, low - 2 * pad), high + pad], nice=True),
        axis=alt.Axis(tickCount=5, format="$~s"),
    )
    line = alt.Chart().encode(x=x, y=y)
    gradient = alt.Gradient(
        gradient="linear",
        x1=0,
        x2=0,
        y1=0,
        y2=1,
        stops=[
            alt.GradientStop(offset=0, color="#98bdff"),
            alt.GradientStop(offset=1, color="#f5f9ff"),
        ],
    )
    area = line.mark_area(color=gradient, opacity=0.75, interpolate="monotone", clip=True)
    curve = line.mark_line(color=BLUE, strokeWidth=2.6, interpolate="monotone")
    average = (
        alt.Chart()
        .mark_rule(color=TEAL, strokeDash=[6, 5], strokeWidth=1.6)
        .encode(y=alt.Y("mean(Sales):Q", axis=alt.Axis(tickCount=5, format="$~s")))
    )
    hover = alt.selection_point(
        fields=["Date"], nearest=True, on="pointerover", empty=False, clear="pointerout"
    )
    points = line.mark_circle(size=85, color=BLUE, stroke="white", strokeWidth=2).encode(
        opacity=alt.condition(hover, alt.value(1), alt.value(1 if len(sales) == 1 else 0))
    )
    cursor = (
        alt.Chart()
        .mark_rule(color="#a4b3ce")
        .encode(
            x=x,
            opacity=alt.condition(hover, alt.value(1), alt.value(0)),
            tooltip=[
                alt.Tooltip("Date:T", format="%b %Y" if monthly else "%b %d, %Y"),
                alt.Tooltip("Sales:Q", format="$,.0f"),
            ],
        )
        .add_params(hover)
    )
    chart = (
        alt.layer(area, average, curve, points, cursor, data=data)
        .properties(height=235, background="white")
        .configure_view(stroke=None)
        .configure_axis(
            title=None,
            domain=False,
            ticks=False,
            labelColor="#65738c",
            labelFont="InterLocal, sans-serif",
            labelFontSize=12,
            labelPadding=10,
            gridColor="#e6ebf3",
            gridDash=[4, 4],
        )
    )
    st.altair_chart(chart, use_container_width=True, theme=None)


@st.dialog("Store rankings")
def store_rankings(ranked):
    st.dataframe(
        ranked.rename("Total sales").reset_index(),
        hide_index=True,
        column_config={
            "Store": st.column_config.NumberColumn(format="Store %d"),
            "Total sales": st.column_config.NumberColumn(format="dollar"),
        },
        use_container_width=True,
    )


def breakdown(df):
    left, right = st.columns([1.16, 1])
    ranked = df.groupby("Store").Weekly_Sales.sum().sort_values(ascending=False)
    with left, st.container(border=True, key="ranking"):
        heading, more = st.columns([2, 1], vertical_alignment="center")
        with heading:
            section("Top performing stores")
        with more:
            if st.button("View all", icon=":material/arrow_outward:", type="tertiary"):
                store_rankings(ranked)
        rows = "".join(
            f'<div class="rank"><span>Store {store}</span><div><i style="width:{amount / ranked.max():.2%}"></i></div>'
            f"<b>${amount / 1e6:,.2f}M</b></div>"
            for store, amount in ranked.head(5).items()
        )
        st.html(f'<div class="ranks">{rows}</div>')
    with right, st.container(border=True, key="annual"):
        section("Sales by year")
        yearly = df.groupby("Year").Weekly_Sales.sum()
        total = yearly.sum()
        stops, items, start = [], [], 0
        for index, (year, amount) in enumerate(yearly.items()):
            color = [BLUE, TEAL, PURPLE][index % 3]
            share = amount / total
            gap = min(0.006, share / 4) if len(yearly) > 1 else 0
            stops.append(
                f"{color} {start:.5%} {start+share-gap:.5%}, white {start+share-gap:.5%} {start+share:.5%}"
            )
            items.append(f'<div><i style="background:{color}"></i>{year}<b>{share:.1%}</b></div>')
            start += share
        unit, divisor = ("B", 1e9) if total >= 1e9 else ("M", 1e6)
        st.html(
            f"""
          <div class="annual">
            <div class="ring" style="background:conic-gradient({','.join(stops)})">
              <div><b>${total/divisor:.2f}{unit}</b>Total sales</div>
            </div>
            <div class="shares">{''.join(items)}</div>
          </div>"""
        )


def feature_bars(frame):
    rows = "".join(
        f'<div class="rank"><span>{name.replace("_", " ")}</span><div><i style="width:{weight:.3%}"></i></div>'
        f"<b>{weight:.2%}</b></div>"
        for name, weight in frame.values
    )
    st.html(f'<div class="features">{rows}</div>')
