import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ------------------------------------------------------------------ Page Configuration
st.set_page_config(
    page_title="Air Quality Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

px.defaults.template = "plotly_white"

# ------------------------------------------------------------------ High-Contrast Color System
PALETTE = {
    "bg_app": "#0F172A",          # Deep Slate Dark Background
    "bg_sidebar": "#020617",      # Near-Black Sidebar for Sharp Contrast
    "card_bg": "#FFFFFF",         # Crisp White Card Surface
    "text_light": "#F8FAFC",      # Pure Light Text on Dark Surfaces
    "text_dark": "#020617",       # Ultra-Dark Ink on White Cards
    "text_sub_dark": "#1E293B",   # High-Contrast Slate on White Cards
    "border_dark": "#334155",     # Crisp Slate Border
    "border_light": "#CBD5E1",    # Crisp Card Border
    "accent": "#2563EB",          # Royal Blue Accent
    "good": "#15803D",            # Deep Emerald (Within WHO Limit)
    "warning": "#B45309",         # Deep Amber (Elevated)
    "danger": "#DC2626",          # Crimson Red (Exceeds WHO Limit)
}

SEASON_COLORS = {
    "Winter": "#1D4ED8",  # Vivid Blue
    "Spring": "#047857",  # Deep Emerald
    "Summer": "#D97706",  # Rich Amber
    "Autumn": "#C2410C",  # Deep Rust Orange
}

DAYTYPE_COLORS = {
    "Weekday": "#1E3A8A",
    "Weekend": "#0F766E",
}

MULTI_POLLUTANT_SEQ = [
    "#1E3A8A", "#DC2626", "#0F766E", "#B45309", "#6D28D9",
    "#0369A1", "#BE123C", "#15803D", "#4338CA", "#9A3412",
]

# ------------------------------------------------------------------ Crisp High-Contrast CSS
st.markdown(
    f"""
    <style>
    /* Base App Canvas */
    .stApp {{
        background-color: {PALETTE["bg_app"]};
        color: {PALETTE["text_light"]};
        font-family: "Inter", "Segoe UI", Roboto, Arial, sans-serif;
        -webkit-font-smoothing: antialiased;
    }}

    .block-container {{
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
    }}

    /* Sharp Headings & Body Typography (Zero Fading) */
    h1, h2, h3, h4, h5, h6,
    .stMarkdown p, .stMarkdown span, .stMarkdown strong,
    div[data-testid="stWidgetLabel"] label,
    div[data-testid="stWidgetLabel"] p {{
        color: {PALETTE["text_light"]} !important;
        opacity: 1 !important;
        font-weight: 700 !important;
    }}

    /* Sidebar High-Contrast Styling */
    section[data-testid="stSidebar"] {{
        background-color: {PALETTE["bg_sidebar"]} !important;
        border-right: 1px solid {PALETTE["border_dark"]};
    }}
    section[data-testid="stSidebar"] * {{
        color: {PALETTE["text_light"]} !important;
        opacity: 1 !important;
    }}
    section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div,
    section[data-testid="stSidebar"] .stMultiSelect div[data-baseweb="select"] > div,
    section[data-testid="stSidebar"] .stDateInput input {{
        background-color: #1E293B !important;
        color: #FFFFFF !important;
        border: 1px solid #475569 !important;
        font-weight: 600 !important;
    }}

    /* Main Content Selectboxes */
    div[data-baseweb="select"] > div {{
        background-color: #1E293B !important;
        color: #FFFFFF !important;
        border: 1px solid #475569 !important;
        font-weight: 600 !important;
    }}
    div[data-baseweb="select"] span {{
        color: #FFFFFF !important;
        opacity: 1 !important;
    }}

    /* Main Gradient Header */
    .dashboard-header {{
        background: linear-gradient(135deg, #020617 0%, #1E3A8A 55%, #2563EB 100%);
        border: 1px solid #3B82F6;
        padding: 24px 30px;
        border-radius: 12px;
        margin-bottom: 1.4rem;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.35);
    }}
    .dashboard-header h1 {{
        margin: 0;
        font-size: 28px;
        font-weight: 900 !important;
        letter-spacing: -0.02em;
        color: #FFFFFF !important;
        opacity: 1 !important;
    }}
    .dashboard-header p {{
        margin: 8px 0 0 0;
        font-size: 15px;
        font-weight: 600 !important;
        color: #E2E8F0 !important;
        opacity: 1 !important;
    }}

    /* Bright White Metric Cards with Ultra-Dark Bold Typography */
    div[data-testid="stMetric"] {{
        background-color: {PALETTE["card_bg"]} !important;
        border: 1px solid {PALETTE["border_light"]} !important;
        border-left: 6px solid {PALETTE["accent"]} !important;
        padding: 16px 18px !important;
        border-radius: 10px !important;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.25) !important;
    }}
    div[data-testid="stMetricLabel"] p,
    div[data-testid="stMetricLabel"] label {{
        color: {PALETTE["text_sub_dark"]} !important;
        font-size: 13px !important;
        font-weight: 800 !important;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        opacity: 1 !important;
    }}
    div[data-testid="stMetricValue"] div {{
        color: {PALETTE["text_dark"]} !important;
        font-size: 30px !important;
        font-weight: 900 !important;
        opacity: 1 !important;
    }}
    div[data-testid="stMetricDelta"] div,
    div[data-testid="stMetricDelta"] span {{
        color: {PALETTE["text_sub_dark"]} !important;
        font-size: 12px !important;
        font-weight: 700 !important;
        opacity: 1 !important;
    }}

    /* High-Contrast Color Legend Strip */
    .color-legend-bar {{
        display: flex;
        flex-wrap: wrap;
        gap: 16px;
        align-items: center;
        background-color: #FFFFFF;
        border: 1px solid {PALETTE["border_light"]};
        border-radius: 10px;
        padding: 10px 16px;
        margin-top: 0.75rem;
        margin-bottom: 1.25rem;
        font-size: 13px;
        font-weight: 700;
        color: {PALETTE["text_dark"]};
    }}
    .legend-item {{
        display: inline-flex;
        align-items: center;
        color: {PALETTE["text_dark"]};
        font-weight: 700;
    }}
    .legend-dot {{
        display: inline-block;
        width: 11px;
        height: 11px;
        border-radius: 50%;
        margin-right: 6px;
        border: 1px solid rgba(0, 0, 0, 0.25);
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ Data Loading
BASE = os.path.dirname(os.path.abspath(__file__))


@st.cache_data
def load_data() -> pd.DataFrame:
    path = os.path.join(BASE, "processed_data.csv")
    df = pd.read_csv(path, parse_dates=["datetime"], index_col="datetime")
    df = df.sort_index()
    df = df.loc[:, ~df.columns.str.contains("^Unnamed")]
    return df


df = load_data()

POLL_ALL = ["SO2", "NO", "NO2", "NOX", "CO", "CO 8hr", "O3", "O3 8hr", "PM2.5", "PM10"]
MET_ALL = ["Wind Speed", "Wind Dir", "Temperature", "RH", "Solar Rad", "BP", "Rain", "V Wind Speed"]
POLL = [c for c in POLL_ALL if c in df.columns]
MET = [c for c in MET_ALL if c in df.columns]
NUM = POLL + MET
SEASONS = [s for s in ["Winter", "Spring", "Summer", "Autumn"] if "season" in df.columns and s in df["season"].unique()]
DIRS = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
WHO = {"PM2.5": 15, "PM10": 45, "NO2": 25, "SO2": 40}  # WHO 2021 24h guideline (ug/m3)
DEFAULT_FOCUS = "PM2.5" if "PM2.5" in POLL else POLL[0]

AGG_MAP = {
    "Raw (as recorded)": "raw",
    "Daily mean": "D",
    "Weekly mean": "W",
    "Monthly mean": "MS",
}


def style_plotly_chart(fig: go.Figure, height: int = 420) -> go.Figure:
    """Apply crisp, high-contrast typography and spacing to every Plotly figure."""
    fig.update_layout(
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=13, color="#020617"),
        title=dict(
            font=dict(size=17, color="#020617", family="Inter, Segoe UI, Arial, sans-serif"),
            x=0.02,
            xanchor="left",
            y=0.96,
        ),
        legend=dict(
            font=dict(size=12, color="#020617"),
            bgcolor="rgba(255,255,255,0.95)",
            bordercolor="#CBD5E1",
            borderwidth=1,
        ),
        margin=dict(l=55, r=30, t=65, b=50),
    )
    fig.update_xaxes(
        title_font=dict(size=13, color="#020617"),
        tickfont=dict(size=12, color="#0F172A"),
        gridcolor="#E2E8F0",
        linecolor="#94A3B8",
        automargin=True,
    )
    fig.update_yaxes(
        title_font=dict(size=13, color="#020617"),
        tickfont=dict(size=12, color="#0F172A"),
        gridcolor="#E2E8F0",
        linecolor="#94A3B8",
        automargin=True,
    )
    return fig


# ------------------------------------------------------------------ Header Banner
min_dt = df.index.min()
max_dt = df.index.max()
st.markdown(
    f"""
    <div class="dashboard-header">
        <h1>Air Quality Analytics Dashboard</h1>
        <p>{len(df):,} Records &nbsp;|&nbsp; {min_dt:%d %b %Y} – {max_dt:%d %b %Y}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ Sidebar Controls
with st.sidebar:
    st.markdown("## Dashboard Controls")

    date_range = st.date_input(
        "Date range",
        value=(min_dt.date(), max_dt.date()),
        min_value=min_dt.date(),
        max_value=max_dt.date(),
    )

    pols = st.multiselect(
        "Pollutants (trend chart)",
        options=POLL,
        default=[DEFAULT_FOCUS],
    )

    focus = st.selectbox(
        "Focus pollutant",
        options=POLL,
        index=POLL.index(DEFAULT_FOCUS),
    )

    agg_label = st.selectbox(
        "Aggregation",
        options=list(AGG_MAP.keys()),
        index=1,
    )
    agg = AGG_MAP[agg_label]

    seasons = st.multiselect(
        "Seasons",
        options=SEASONS,
        default=SEASONS,
    )

    st.markdown("---")
    st.markdown("### Color Context Guide")
    st.markdown("• **Heat Intensity:** Yellow → Orange → Red (`YlOrRd`)")
    st.markdown("• **WHO Limit:** Dashed Crimson Line (`#DC2626`)")
    st.markdown("• **Seasons:** Blue (Winter), Green (Spring), Amber (Summer), Rust (Autumn)")

# Handle partial date selection while user clicks start/end dates
if isinstance(date_range, (tuple, list)):
    if len(date_range) == 2:
        start_date, end_date = date_range
    elif len(date_range) == 1:
        start_date = end_date = date_range[0]
    else:
        start_date, end_date = min_dt.date(), max_dt.date()
else:
    start_date = end_date = date_range

# Filter dataset
d = df.loc[str(start_date):str(end_date)]
if seasons and "season" in d.columns:
    d = d[d["season"].isin(seasons)]

if d.empty or d[focus].dropna().empty:
    st.warning("No data available for the selected filters. Adjust your date range, seasons, or pollutant.")
    st.stop()

pols = pols or [focus]

# ------------------------------------------------------------------ KPI Metric Cards
s = d[focus].dropna()
has_who = focus in WHO
dm = d[focus].resample("D").mean().dropna() if has_who else pd.Series(dtype=float)
show_who_card = has_who and len(dm) > 0

kpi_cols = st.columns(6 if show_who_card else 5)
kpi_cols[0].metric(f"Mean {focus}", f"{s.mean():.1f}")
kpi_cols[1].metric("Median", f"{s.median():.1f}")
kpi_cols[2].metric("95th Percentile", f"{s.quantile(0.95):.1f}")
kpi_cols[3].metric("Maximum", f"{s.max():.1f}", f"{s.idxmax():%d %b %Y %H:%M}", delta_color="off")
kpi_cols[4].metric("Data Coverage", f"{d[focus].notna().mean() * 100:.0f}%", f"{len(s):,} valid rows", delta_color="off")

if show_who_card:
    exceed_pct = (dm > WHO[focus]).mean() * 100
    exceed_days = int((dm > WHO[focus]).sum())
    kpi_cols[5].metric(
        "Days > WHO Limit",
        f"{exceed_pct:.0f}%",
        f"{exceed_days} of {len(dm)} days (>{WHO[focus]})",
        delta_color="off",
    )

# Visual Color Legend Bar
st.markdown(
    f"""
    <div class="color-legend-bar">
        <span><strong>COLOR CONTEXT:</strong></span>
        <span class="legend-item"><span class="legend-dot" style="background:{PALETTE['good']};"></span>Within WHO Guideline</span>
        <span class="legend-item"><span class="legend-dot" style="background:{PALETTE['warning']};"></span>Elevated Concentration</span>
        <span class="legend-item"><span class="legend-dot" style="background:{PALETTE['danger']};"></span>Exceeds WHO Limit</span>
        <span class="legend-item"><span class="legend-dot" style="background:{SEASON_COLORS['Winter']};"></span>Winter</span>
        <span class="legend-item"><span class="legend-dot" style="background:{SEASON_COLORS['Spring']};"></span>Spring</span>
        <span class="legend-item"><span class="legend-dot" style="background:{SEASON_COLORS['Summer']};"></span>Summer</span>
        <span class="legend-item"><span class="legend-dot" style="background:{SEASON_COLORS['Autumn']};"></span>Autumn</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ Time-Series Trend Chart
r = d[pols] if agg == "raw" else d[pols].resample(agg).mean()
ts = px.line(
    r.reset_index(),
    x="datetime",
    y=pols,
    color_discrete_sequence=MULTI_POLLUTANT_SEQ,
    title=f"Pollutant Concentration Trend ({agg_label})",
    labels={"datetime": "Date / Time", "value": "Concentration"},
)
if focus in pols and focus in WHO:
    ts.add_hline(
        y=WHO[focus],
        line_dash="dash",
        line_width=2.5,
        line_color=PALETTE["danger"],
        annotation_text=f"WHO 24h Guideline ({WHO[focus]})",
        annotation_position="top left",
        annotation_font=dict(size=12, color=PALETTE["danger"]),
    )
ts = style_plotly_chart(ts, height=450)
ts.update_layout(legend_title_text="Pollutant", yaxis_title="Concentration", hovermode="x unified")
ts.update_xaxes(rangeslider_visible=True)
st.plotly_chart(ts, use_container_width=True)

# ------------------------------------------------------------------ 2x2 Grid: Diurnal, Heatmap, Season, Distribution
col1, col2 = st.columns(2)

with col1:
    tmp = d[[focus, "hour", "is_weekend"]].copy()
    tmp["Day type"] = np.where(tmp["is_weekend"] == 1, "Weekend", "Weekday")
    g = tmp.groupby(["hour", "Day type"], as_index=False)[focus].mean()
    diurnal = px.line(
        g,
        x="hour",
        y=focus,
        color="Day type",
        color_discrete_map=DAYTYPE_COLORS,
        markers=True,
        title=f"{focus} — Diurnal Profile (Weekday vs Weekend)",
        labels={"hour": "Hour of Day (0–23)", focus: f"Mean {focus}"},
    )
    diurnal = style_plotly_chart(diurnal, height=410)
    diurnal.update_xaxes(dtick=2)
    st.plotly_chart(diurnal, use_container_width=True)

    box = px.box(
        d.dropna(subset=[focus]),
        x="season",
        y=focus,
        color="season",
        color_discrete_map=SEASON_COLORS,
        points=False,
        category_orders={"season": SEASONS},
        title=f"{focus} — Seasonal Distribution",
        labels={"season": "Season", focus: f"{focus} Concentration"},
    )
    box = style_plotly_chart(box, height=410)
    box.update_layout(showlegend=False)
    st.plotly_chart(box, use_container_width=True)

with col2:
    pv = d.pivot_table(index="hour", columns="month", values=focus, aggfunc="mean")
    heat = px.imshow(
        pv,
        aspect="auto",
        color_continuous_scale="YlOrRd",
        labels=dict(x="Month", y="Hour of Day", color=focus),
        title=f"{focus} — Hour × Month Heatmap",
    )
    heat = style_plotly_chart(heat, height=410)
    heat.update_xaxes(dtick=1)
    heat.update_yaxes(dtick=2)
    heat.update_coloraxes(colorbar_tickfont=dict(color="#020617"), colorbar_title_font=dict(color="#020617"))
    st.plotly_chart(heat, use_container_width=True)

    hist = px.histogram(
        d,
        x=focus,
        nbins=60,
        marginal="box",
        color_discrete_sequence=[PALETTE["accent"]],
        title=f"{focus} — Frequency Distribution",
        labels={focus: f"{focus} Concentration", "count": "Record Count"},
    )
    if focus in WHO:
        hist.add_vline(
            x=WHO[focus],
            line_dash="dash",
            line_width=2.5,
            line_color=PALETTE["danger"],
            annotation_text=f"WHO ({WHO[focus]})",
            annotation_position="top right",
            annotation_font=dict(size=12, color=PALETTE["danger"]),
        )
    hist = style_plotly_chart(hist, height=410)
    hist.update_yaxes(title_text="Record Count", row=1, col=1)
    st.plotly_chart(hist, use_container_width=True)

# ------------------------------------------------------------------ Scatter Explorer
st.markdown("### Scatter Explorer")
sc_col1, sc_col2, sc_col3 = st.columns(3)
with sc_col1:
    xvar = st.selectbox("X axis", options=NUM, index=0)
with sc_col2:
    yvar = st.selectbox("Y axis", options=NUM, index=NUM.index(DEFAULT_FOCUS))
with sc_col3:
    cvar = st.selectbox("Colour by", options=["none"] + NUM, index=0)

cols = list(dict.fromkeys([xvar, yvar] + ([] if cvar == "none" else [cvar])))
sc = d[cols].dropna()
if len(sc) > 5000:
    sc = sc.sample(5000, random_state=1)

scatter = px.scatter(
    sc,
    x=xvar,
    y=yvar,
    color=None if cvar == "none" else cvar,
    color_discrete_sequence=[PALETTE["accent"]],
    opacity=0.65,
    color_continuous_scale="Turbo",
    title=f"Relationship: {yvar} vs {xvar}",
    labels={xvar: xvar, yvar: yvar},
)
scatter = style_plotly_chart(scatter, height=490)
if cvar != "none":
    scatter.update_coloraxes(colorbar_tickfont=dict(color="#020617"), colorbar_title_font=dict(color="#020617"))
st.plotly_chart(scatter, use_container_width=True)

# ------------------------------------------------------------------ Correlation Matrix & Wind Roses
corr_col, wind_col = st.columns(2)

with corr_col:
    corr = px.imshow(
        d[NUM].corr(),
        text_auto=".2f",
        zmin=-1,
        zmax=1,
        aspect="auto",
        color_continuous_scale="RdBu_r",
        title="Correlation Matrix (Blue = Negative, Red = Positive)",
    )
    corr = style_plotly_chart(corr, height=760)
    corr.update_traces(textfont=dict(size=10, color="#020617"))
    corr.update_coloraxes(colorbar_tickfont=dict(color="#020617"), colorbar_title_font=dict(color="#020617"))
    st.plotly_chart(corr, use_container_width=True)

with wind_col:
    if {"Wind Dir", "Wind Speed"} <= set(d.columns):
        w = d[["Wind Dir", "Wind Speed", focus]].dropna().copy()
        if len(w) > 0:
            w["dir"] = (((w["Wind Dir"] + 11.25) % 360) // 22.5).astype(int).map(dict(enumerate(DIRS)))
            w["speed"] = pd.cut(
                w["Wind Speed"],
                [0, 1, 2, 3, 5, 8, 100],
                labels=["0-1", "1-2", "2-3", "3-5", "5-8", ">8"],
                include_lowest=True,
            )
            fq = w.groupby(["dir", "speed"], observed=False).size().reset_index(name="n")
            fq["% of time"] = fq["n"] / fq["n"].sum() * 100
            wf = px.bar_polar(
                fq,
                r="% of time",
                theta="dir",
                color="speed",
                category_orders={"dir": DIRS},
                color_discrete_sequence=px.colors.sequential.Viridis_r,
                title="Wind Rose — Wind Speed Frequency (m/s)",
                labels={"speed": "Speed (m/s)"},
            )
            wf = style_plotly_chart(wf, height=370)
            wf.update_polars(
                bgcolor="#F8FAFC",
                angularaxis=dict(
                    direction="clockwise",
                    rotation=90,
                    tickfont=dict(size=11, color="#020617"),
                    gridcolor="#CBD5E1",
                ),
                radialaxis=dict(
                    tickfont=dict(size=10, color="#020617"),
                    gridcolor="#CBD5E1",
                ),
            )

            pr = w.groupby("dir", observed=False)[focus].mean().reindex(DIRS).reset_index()
            wp = px.bar_polar(
                pr,
                r=focus,
                theta="dir",
                color=focus,
                color_continuous_scale="YlOrRd",
                title=f"Pollution Rose — Mean {focus} by Wind Direction",
            )
            wp = style_plotly_chart(wp, height=370)
            wp.update_coloraxes(colorbar_tickfont=dict(color="#020617"), colorbar_title_font=dict(color="#020617"))
            wp.update_polars(
                bgcolor="#F8FAFC",
                angularaxis=dict(
                    direction="clockwise",
                    rotation=90,
                    tickfont=dict(size=11, color="#020617"),
                    gridcolor="#CBD5E1",
                ),
                radialaxis=dict(
                    tickfont=dict(size=10, color="#020617"),
                    gridcolor="#CBD5E1",
                ),
            )

            st.plotly_chart(wf, use_container_width=True)
            st.plotly_chart(wp, use_container_width=True)
        else:
            st.info("Wind data not available for the selected filters.")
    else:
        st.info("Wind direction/speed columns not found in dataset.")
