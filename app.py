
import streamlit as st
import pandas as pd

def normalize_pomt_percentages(df):

    if not isinstance(df, pd.DataFrame):
        return df

    df = df.copy()

    percentage_columns = [
        "Handwriting",
        "Presentation Quality",
        "Split-Up Compliance",
        "Collection",
        "Collection Compliance",
        "Overall Quality",
        "HW",
        "PQ",
        "SUC"
    ]

    for col in percentage_columns:

        if col in df.columns:

            values = pd.to_numeric(
                df[col], errors="coerce"
            )

            valid = values.dropna()

            # Convert fractional scores to percentages
            if (
                not valid.empty
                and valid.min() >= 0
                and valid.max() <= 1
            ):
                df[col] = (values * 100).round(2)

    return df


def read_pomt_csv(*args, **kwargs):
    return normalize_pomt_percentages(
        pd.read_csv(*args, **kwargs)
    )


def read_pomt_excel(*args, **kwargs):
    data = pd.read_excel(*args, **kwargs)

    if isinstance(data, dict):
        return {
            key: normalize_pomt_percentages(value)
            for key, value in data.items()
        }

    return normalize_pomt_percentages(data)


import numpy as np
import plotly.express as px
import hmac
import io

from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="POMT Notebook Observation Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# PREMIUM MIDNIGHT BLUE & EMERALD SIDEBAR
from premium_sidebar import (
    apply_premium_sidebar,
    render_sidebar_footer
)

apply_premium_sidebar()


# ==========================================
# 2. PROFESSIONAL STYLING
# ==========================================

st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stMetric"] {
    border: 1px solid #D6DFE8;
    border-radius: 12px;
    padding: 18px;
}

h1, h2, h3 {
    font-weight: 700;
}

.stButton button,
.stDownloadButton button {
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)

COLORS = [
    "#2563EB",
    "#0F766E",
    "#D97706",
    "#7C3AED"
]

QUALITY = [
    "Handwriting",
    "Presentation Quality",
    "Split-Up Compliance"
]

PARAMETERS = QUALITY + ["Collection"]

REQUIRED = [
    "Grade",
    "Section",
    "Subject",
    "Notebooks Collected",
    "Total Strength"
] + QUALITY


# ==========================================
# 3. SYNTHETIC PORTFOLIO DATA
# ==========================================

@st.cache_data
def demo_dataset():

    rng = np.random.default_rng(42)
    rows = []

    for grade in range(1, 13):

        for section in ["DELTA", "IOTA", "OMEGA"]:

            for subject in ["MATH", "SCI", "ELA", "HIN"]:

                expected = int(rng.integers(25, 41))
                collected = int(rng.integers(10, expected + 1))

                rows.append({
                    "Grade": f"STD-{grade}",
                    "Section": section,
                    "Subject": subject,
                    "Notebooks Collected": collected,
                    "Total Strength": expected,
                    "Handwriting": round(float(rng.uniform(35, 95)), 2),
                    "Presentation Quality": round(float(rng.uniform(45, 98)), 2),
                    "Split-Up Compliance": round(float(rng.uniform(30, 98)), 2)
                })

    return pd.DataFrame(rows)


# ==========================================
# 4. AUTHENTICATION
# ==========================================

st.sidebar.title("📊 POMT Analytics")
st.sidebar.caption("Academic Intelligence Dashboard 6.0")

mode = st.sidebar.radio(
    "Data access",
    ["Public Demo", "Official School Dashboard"]
)

if mode == "Public Demo":

    df = demo_dataset()

else:

    pass  # Authentication removed

    pass  # Authentication removed

    pass  # Authentication removed

    if st.sidebar.button("Sign out"):
        st.session_state.authenticated = False
        st.rerun()

    uploaded = st.sidebar.file_uploader(
        "Upload academic dataset",
        type=["csv", "xlsx"]
    )

    try:

        if uploaded is not None:

            if uploaded.name.lower().endswith(".csv"):
                df = read_pomt_csv(uploaded)

            else:
                df = read_pomt_excel(uploaded)

        else:

            df = read_pomt_csv(
                Path(__file__).parent /
                "cleaned_pomt_notebook_analysis.csv"
            )

    except Exception as e:

        st.error(f"Unable to load dataset: {e}")
        st.stop()


# ==========================================
# 5. DATA VALIDATION
# ==========================================

df.columns = df.columns.str.strip()

missing_columns = [
    col for col in REQUIRED
    if col not in df.columns
]

if missing_columns:

    st.error(
        f"Required columns missing: {missing_columns}"
    )

    st.write("Available columns:", list(df.columns))
    st.stop()

df = df[REQUIRED].copy()

for col in ["Grade", "Section", "Subject"]:

    df[col] = (
        df[col]
        .astype("string")
        .str.strip()
        .str.upper()
    )

for col in QUALITY + [
    "Notebooks Collected",
    "Total Strength"
]:

    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

invalid_rows = (

    df[REQUIRED].isna().any(axis=1)

    | (df[["Grade", "Section", "Subject"]] == "")
      .any(axis=1)

    | (df["Total Strength"] < 0)

    | (df["Notebooks Collected"] < 0)

    | (
        df["Notebooks Collected"] >
        df["Total Strength"]
    )

    | (df[QUALITY] < 0).any(axis=1)

    | (df[QUALITY] > 100).any(axis=1)

)

if invalid_rows.any():

    st.error(
        f"{int(invalid_rows.sum())} invalid rows detected. "
        "Please correct the dataset before proceeding."
    )

    percentage_dataframe(df[invalid_rows])
    st.stop()

duplicate_count = int(df.duplicated().sum())

if duplicate_count:

    st.warning(
        f"{duplicate_count} duplicate records detected. "
        "Review these before interpreting totals."
    )

df["Collection"] = np.where(
    df["Total Strength"] > 0,
    100 * df["Notebooks Collected"] /
    df["Total Strength"],
    np.nan
)

df["Overall Quality"] = df[QUALITY].mean(axis=1)


# ==========================================
# 6. NAVIGATION
# ==========================================

page = st.sidebar.radio(

    "Navigate",

    [
        "Executive Overview",
        "Grade Analysis",
        "Section Analysis",
        "Subject Analysis",
        "Detailed Comparison",
        "Performance Heatmap",
        "Rankings",
        "Smart Insights",
        "Data Explorer",
        "Reports & Downloads"
    ]

)


# ==========================================
# 7. GLOBAL FILTERS
# ==========================================

st.sidebar.divider()
st.sidebar.subheader("Dashboard Filters")

grade_order = (
    ["NUR", "K1", "K2"] +
    [f"STD-{n}" for n in range(1, 13)]
)

def sort_grades(values):

    return sorted(
        values,
        key=lambda x: (
            grade_order.index(x)
            if x in grade_order
            else 999,
            x
        )
    )

grade_options = sort_grades(
    df["Grade"].unique().tolist()
)

section_options = sorted(
    df["Section"].unique().tolist()
)

subject_options = sorted(
    df["Subject"].unique().tolist()
)

if st.sidebar.button("Reset All Filters"):

    for key in [
        "grade_filter",
        "section_filter",
        "subject_filter",
        "benchmark_filter"
    ]:

        st.session_state.pop(key, None)

selected_grade = st.sidebar.selectbox(
    "Grades",
    ["All Grades"] + grade_options,
    key="grade_filter"
)

grades = (
    grade_options
    if selected_grade == "All Grades"
    else [selected_grade]
)

selected_section = st.sidebar.selectbox(
    "Sections",
    ["All Sections"] + section_options,
    key="section_filter"
)

sections = (
    section_options
    if selected_section == "All Sections"
    else [selected_section]
)

selected_subject = st.sidebar.selectbox(
    "Subjects",
    ["All Subjects"] + subject_options,
    key="subject_filter"
)

subjects = (
    subject_options
    if selected_subject == "All Subjects"
    else [selected_subject]
)

benchmark = st.sidebar.slider(
    "Performance Benchmark (%)",
    min_value=0,
    max_value=100,
    value=80,
    step=5,
    key="benchmark_filter"
)

filtered = df[

    df["Grade"].isin(grades)

    & df["Section"].isin(sections)

    & df["Subject"].isin(subjects)

].copy()

if filtered.empty:

    st.warning(
        "No matching records. "
        "Change your filters or reset all filters."
    )

    st.stop()


# ==========================================
# 8. ANALYTICAL FUNCTIONS
# ==========================================

def summarise(data, category):

    result = data.groupby(
        category,
        as_index=False
    ).agg({

        "Notebooks Collected": "sum",
        "Total Strength": "sum",
        "Handwriting": "mean",
        "Presentation Quality": "mean",
        "Split-Up Compliance": "mean"

    })

    result["Collection"] = np.where(

        result["Total Strength"] > 0,

        100 * result["Notebooks Collected"] /
        result["Total Strength"],

        np.nan

    )

    result["Overall Quality"] = (
        result[QUALITY].mean(axis=1)
    )

    return result


def performance_chart(data, category, parameters):

    fig = px.bar(

        data,

        x=category,

        y=parameters,

        barmode="group",

        color_discrete_sequence=COLORS,

        category_orders={
            "Grade": grade_order
        }

    )

    fig.add_hline(

        y=benchmark,

        line_dash="dash",

        line_color="#D97706",

        annotation_text=f"Target: {benchmark}%"

    )

    fig.update_yaxes(
        range=[0, 105],
        title="Performance (%)"
    )

    fig.update_layout(
        template="plotly_white",
        legend_orientation="h",
        legend_y=-0.25,
        height=450
    )

    return fig


def classify(value):

    if pd.isna(value):
        return "Not Available"

    if value >= 90:
        return "Excellent"

    if value >= 80:
        return "Very Good"

    if value >= 70:
        return "Good"

    if value >= 50:
        return "Needs Improvement"

    return "Critical"


# ==========================================
# 9. CALCULATE CORE KPIs
# ==========================================

expected = filtered["Total Strength"].sum()

collected = filtered["Notebooks Collected"].sum()

pending = expected - collected

collection_rate = (
    collected / expected * 100
    if expected > 0
    else np.nan
)

hw = filtered["Handwriting"].mean()

pq = filtered["Presentation Quality"].mean()

su = filtered["Split-Up Compliance"].mean()

overall = filtered["Overall Quality"].mean()

scores = pd.DataFrame({

    "Parameter": [

        "Collection",
        "Handwriting",
        "Presentation Quality",
        "Split-Up Compliance"

    ],

    "Score": [collection_rate, hw, pq, su]

})

scores["Benchmark Gap"] = (
    scores["Score"] - benchmark
)



# ==========================================
# 10. DASHBOARD HEADER
# ==========================================

import base64
import mimetypes
import plotly.io as pio

pio.templates.default = "plotly_white"
pio.templates["plotly_white"].layout.font.size = 15

st.markdown("""
<style>

/* Increase overall font size */

html {
    font-size: 17px;
}

[data-testid="stMarkdownContainer"] p {
    font-size: 17px;
    line-height: 1.5;
}

[data-testid="stSidebar"] label {
    font-size: 16px;
    font-weight: 500;
}

[data-testid="stMetricLabel"] p {
    font-size: 16px;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    font-size: 32px;
    font-weight: 700;
}

h1 {
    font-size: 34px !important;
    font-weight: 800 !important;
}

h2 {
    font-size: 27px !important;
    font-weight: 700 !important;
}

h3 {
    font-size: 22px !important;
    font-weight: 600 !important;
}

/* School building banner */

.school-banner {
    width: 100%;
    height: clamp(160px, 24vw, 260px);
    object-fit: cover;
    object-position: center 43%;
    border-radius: 14px;
    border-bottom: 5px solid #C9A227;
    box-shadow: 0 5px 18px rgba(0,0,0,0.12);
}

/* School name */

.school-name {
    font-size: clamp(22px, 3vw, 34px);
    font-weight: 800;
    color: #123B63;
    text-align: center;
    margin-top: 20px;
    margin-bottom: 12px;
}

/* Dashboard heading */

.dashboard-heading {
    font-size: clamp(20px, 2.8vw, 30px);
    font-weight: 800;
    text-align: center;
    color: #123B63;
    margin-top: 15px;
    margin-bottom: 22px;
}

/* Golden separator */

.gold-line {
    height: 3px;
    background-color: #C9A227;
    margin: 15px 0;
}

/* Improve cards */

[data-testid="stMetric"] {
    border-radius: 12px;
    padding: 20px;
    border: 1px solid #D6DFE8;
    box-shadow: 0 3px 10px rgba(0,0,0,0.06);
}

</style>
""", unsafe_allow_html=True)


# Locate and crop school image

from PIL import Image, ImageOps



def arrange_grade_order(df):

    import pandas as pd

    if not isinstance(df, pd.DataFrame):
        return df

    if "Grade" not in df.columns:
        return df

    df = df.copy()

    grade_order = {
        "NUR": 0,
        "NURSERY": 0,
        "K1": 1,
        "K2": 2
    }

    for i in range(1, 13):
        grade_order[str(i)] = i + 2

    normalized = (
        df["Grade"]
        .astype(str)
        .str.strip()
        .str.upper()
        .str.replace(r"^(STD|GRADE|CLASS)[\s-]*",
                     "", regex=True)
        .str.replace(r"\.0$", "", regex=True)
        .str.strip()
    )

    df["_grade_order"] = (
        normalized.map(grade_order).fillna(999)
    )

    df = (
        df.sort_values("_grade_order", kind="stable")
        .drop(columns="_grade_order")
        .reset_index(drop=True)
    )

    return df


def percentage_dataframe(data, *args, **kwargs):

    column_config = dict(kwargs.get("column_config") or {})
    column_config["Total Strength"] = "Total Notebook"
    kwargs["column_config"] = column_config

    import pandas as pd
    if isinstance(data, pd.DataFrame) and "Rank" in data.columns:
        data = data.sort_values(
            by="Rank",
            ascending=True,
            kind="stable"
        ).reset_index(drop=True)
    else:
        data = arrange_grade_order(data)

    percentage_columns = [
        "Handwriting",
        "Presentation Quality",
        "Split-Up Compliance",
        "Collection",
        "Collection Compliance",
        "Overall Quality"
    ]

    if isinstance(data, pd.DataFrame):
        formats = {
            col: "{:.2f}%"
            for col in percentage_columns
            if col in data.columns
        }

        if formats:
            data = data.style.format(formats, na_rep="—")

    return st.dataframe(data, *args, **kwargs)



image_dir = Path(__file__).parent / "assets"

school_images = sorted(
    image_dir.glob("school_building.*")
)


# ==========================================
# PREMIUM ROYAL PURPLE & ROSE GOLD HEADER
# ==========================================

from premium_header import render_premium_header

render_premium_header()


# Keep demonstration status visible in sidebar

if mode == "Public Demo":

    st.sidebar.caption("Data source: Synthetic demo")

st.divider()


# ==========================================
# 11. EXECUTIVE OVERVIEW
# ==========================================

if page == "Executive Overview":

    st.header("Executive Performance Summary")

    import html

    st.markdown("""
    <style>

    .pomt-kpi-subtitle {
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        color: #64748B;
        margin-bottom: 22px;
    }

    .pomt-kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 18px;
        margin-bottom: 25px;
    }

    .pomt-kpi-card {
        box-sizing: border-box;
        border-radius: 16px;
        padding: 22px;
        min-height: 180px;
        box-shadow: 0 5px 15px rgba(15,23,42,0.10);
        transition: transform 0.2s ease,
                    box-shadow 0.2s ease;
    }

    .pomt-kpi-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 25px rgba(15,23,42,0.16);
    }

    .pomt-kpi-label {
        font-size: 15px;
        font-weight: 600;
        line-height: 1.4;
    }

    .pomt-kpi-icon {
        font-size: 25px;
    }

    .pomt-kpi-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
    }

    .pomt-kpi-value {
        font-size: clamp(26px, 2.5vw, 38px);
        font-weight: 800;
        margin-top: 18px;
        margin-bottom: 10px;
        letter-spacing: -1px;
    }

    .pomt-kpi-note {
        font-size: 12px;
        line-height: 1.5;
        font-weight: 500;
    }

    .pomt-quality-card {
        background: #FFFFFF;
        color: #0F172A;
        border: 1px solid #E2E8F0;
    }

    .pomt-progress-track {
        position: relative;
        background: #E2E8F0;
        border-radius: 10px;
        height: 10px;
        margin-top: 16px;
        margin-bottom: 12px;
    }

    .pomt-progress-fill {
        height: 10px;
        border-radius: 10px;
    }

    .pomt-benchmark-marker {
        position: absolute;
        top: -3px;
        height: 16px;
        width: 2px;
        background: #334155;
    }

    .pomt-quality-heading {
        font-size: 22px;
        font-weight: 750;
        margin-top: 10px;
        margin-bottom: 18px;
    }

    @media (max-width: 1100px) {
        .pomt-kpi-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }

    @media (max-width: 550px) {
        .pomt-kpi-grid {
            grid-template-columns: 1fr;
        }
    }

    </style>
    """, unsafe_allow_html=True)

    def format_kpi(value, percentage=False):

        if pd.isna(value):
            return "N/A"

        if percentage:
            return f"{value:.2f}%"

        return f"{value:,.0f}"

    def benchmark_status(value):

        if pd.isna(value):
            return "Data unavailable", "#64748B"

        gap = value - benchmark

        if gap >= 0:
            return (
                f"&#8593; {gap:.2f} pp above target",
                "#047857"
            )

        return (
            f"&#8595; {abs(gap):.2f} pp below target",
            "#B91C1C"
        )

    def summary_card(label, value, note, colour, icon):

        return f"""
        <div class="pomt-kpi-card"
             style="background:{colour};color:#FFFFFF;">

            <div class="pomt-kpi-top">
                <div class="pomt-kpi-label">
                    {html.escape(label)}
                </div>
                <div class="pomt-kpi-icon">{icon}</div>
            </div>

            <div class="pomt-kpi-value">
                {value}
            </div>

            <div class="pomt-kpi-note"
                 style="color:#F1F5F9;">
                {note}
            </div>

        </div>
        """

    def quality_card(label, value, colour, icon):

        status, status_colour = benchmark_status(value)

        progress = (
            max(0, min(100, float(value)))
            if pd.notna(value)
            else 0
        )

        return f"""
        <div class="pomt-kpi-card pomt-quality-card"
             style="border-top:5px solid {colour};">

            <div class="pomt-kpi-top">
                <div class="pomt-kpi-label">
                    {html.escape(label)}
                </div>
                <div class="pomt-kpi-icon">{icon}</div>
            </div>

            <div class="pomt-kpi-value"
                 style="color:{colour};">
                {format_kpi(value, True)}
            </div>

            <div class="pomt-progress-track">

                <div class="pomt-progress-fill"
                     style="width:{progress}%;
                            background:{colour};">
                </div>

                <div class="pomt-benchmark-marker"
                     style="left:calc({benchmark}% - 1px);">
                </div>

            </div>

            <div class="pomt-kpi-note"
                 style="color:#64748B;">
                Benchmark: {benchmark}%
            </div>

            <div class="pomt-kpi-note"
                 style="color:{status_colour};
                        font-weight:700;
                        margin-top:6px;">
                {status}
            </div>

        </div>
        """

    pending_rate = (
        pending / expected * 100
        if expected > 0
        else np.nan
    )

    collection_status, _ = benchmark_status(
        collection_rate
    )

    summary_cards = [

        summary_card(
            "Expected Notebooks",
            format_kpi(expected),
            "Total notebook requirement",
            "#1E3A8A",
            "&#128218;"
        ),

        summary_card(
            "Collected Notebooks",
            format_kpi(collected),
            f"{format_kpi(collection_rate, True)} collected",
            "#047857",
            "&#9989;"
        ),

        summary_card(
            "Pending Notebooks",
            format_kpi(pending),
            f"{format_kpi(pending_rate, True)} remaining",
            "#C2410C",
            "&#9203;"
        ),

        summary_card(
            "Collection Compliance",
            format_kpi(collection_rate, True),
            collection_status,
            "#6D28D9",
            "&#128202;"
        )

    ]

    quality_cards = [

        quality_card(
            "Handwriting",
            hw,
            "#B91C1C",
            "&#9997;"
        ),

        quality_card(
            "Presentation Quality",
            pq,
            "#0F766E",
            "&#128203;"
        ),

        quality_card(
            "Split-Up Compliance",
            su,
            "#7C3AED",
            "&#128197;"
        ),

        quality_card(
            "Overall Quality",
            overall,
            "#2563EB",
            "&#127942;"
        )

    ]

    dashboard_html = (
        '<div class="pomt-kpi-subtitle">'
        'ACADEMIC INTELLIGENCE | NOTEBOOK OBSERVATION'
        '</div>'

        '<div class="pomt-kpi-grid">'
        + "".join(summary_cards) +
        '</div>'

        '<div class="pomt-quality-heading">'
        'Academic Quality Indicators'
        '</div>'

        '<div class="pomt-kpi-grid">'
        + "".join(quality_cards) +
        '</div>'
    )

    # Remove indentation to prevent Markdown code rendering
    dashboard_html = "".join(
        line.strip()
        for line in dashboard_html.splitlines()
    )

    st.markdown(
        dashboard_html,
        unsafe_allow_html=True
    )

    st.divider()

    # PREMIUM EXECUTIVE CHARTS

    import plotly.graph_objects as go

    left, right = st.columns([2, 1])

    parameter_colours = {
        "Collection": "#2563EB",
        "Handwriting": "#DC2626",
        "Presentation Quality": "#0D9488",
        "Split-Up Compliance": "#7C3AED"
    }

    scores["Status"] = np.where(
        scores["Score"].isna(),
        "Unavailable",
        np.where(
            scores["Score"] >= benchmark,
            "Achieved",
            "Below Target"
        )
    )

    with left:

        st.markdown("### Performance Against Benchmark")

        fig = go.Figure()

        fig.add_trace(
            go.Bar(

                x=scores["Parameter"],

                y=scores["Score"],

                marker=dict(
                    color=[
                        parameter_colours.get(p, "#64748B")
                        for p in scores["Parameter"]
                    ],
                    line=dict(
                        color="#FFFFFF",
                        width=1.5
                    )
                ),

                text=[
                    f"<b>{v:.2f}%</b>"
                    if pd.notna(v) else "N/A"
                    for v in scores["Score"]
                ],

                textposition="outside",

                textfont=dict(
                    size=16,
                    color="#0F172A"
                ),

                customdata=scores["Status"],

                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Score: %{y:.2f}%<br>"
                    "Status: %{customdata}"
                    "<extra></extra>"
                ),

                showlegend=False,

                cliponaxis=False
            )
        )

        fig.add_hline(

            y=benchmark,

            line_dash="dash",

            line_width=3,

            line_color="#D97706",

            annotation_text=f"<b>Target: {benchmark}%</b>",

            annotation_font=dict(
                size=14,
                color="#92400E"
            ),

            annotation_position="top right"
        )

        fig.update_layout(

            template="plotly_white",

            height=470,

            bargap=0.30,

            font=dict(
                family="Arial",
                size=14,
                color="#0F172A"
            ),

            xaxis=dict(
                title="<b>Academic Parameters</b>",
                tickfont=dict(
                    size=12,
                    color="#0F172A"
                )
            ),

            yaxis=dict(
                title="<b>Achievement (%)</b>",
                range=[0, 115],
                tickvals=[0, 20, 40, 60, 80, 100],
                ticksuffix="%",
                gridcolor="#E2E8F0"
            ),

            margin=dict(
                l=60,
                r=20,
                t=45,
                b=70
            ),

            paper_bgcolor="#FFFFFF",

            plot_bgcolor="#FFFFFF"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="premium_benchmark_chart"
        )

        for _, row in scores.iterrows():

            if pd.isna(row["Score"]):

                st.caption(
                    f"{row['Parameter']}: Unavailable"
                )

            elif row["Score"] >= benchmark:

                st.markdown(
                    f"**{row['Parameter']}:** "
                    f":green[Achieved]"
                )

            else:

                gap = benchmark - row["Score"]

                st.markdown(
                    f"**{row['Parameter']}:** "
                    f":red[Below Target by {gap:.2f} pp]"
                )

    with right:

        st.markdown("### Notebook Collection Status")

        if expected > 0:

            fig = go.Figure(

                data=[

                    go.Pie(

                        labels=["Collected", "Pending"],

                        values=[collected, pending],

                        hole=0.68,

                        sort=False,

                        marker=dict(

                            colors=[
                                "#0D9488",
                                "#EA580C"
                            ],

                            line=dict(
                                color="#FFFFFF",
                                width=3
                            )
                        ),

                        textinfo="percent",

                        texttemplate="<b>%{percent:.1%}</b>",

                        textposition="inside",

                        textfont=dict(
                            size=17,
                            color="#FFFFFF"
                        ),

                        hovertemplate=(
                            "<b>%{label}</b><br>"
                            "Notebooks: %{value:,.0f}<br>"
                            "Share: %{percent:.2%}"
                            "<extra></extra>"
                        )
                    )
                ]
            )

            fig.update_layout(

                template="plotly_white",

                height=470,

                font=dict(
                    family="Arial",
                    size=15,
                    color="#0F172A"
                ),

                annotations=[

                    dict(

                        text=f"<b>{collection_rate:.2f}%</b>",

                        x=0.5,

                        y=0.55,

                        showarrow=False,

                        font=dict(
                            size=28,
                            color="#0D9488"
                        )
                    ),

                    dict(

                        text="<b>Collected</b>",

                        x=0.5,

                        y=0.43,

                        showarrow=False,

                        font=dict(
                            size=15,
                            color="#334155"
                        )
                    )
                ],

                legend=dict(
                    orientation="h",
                    x=0.5,
                    xanchor="center",
                    y=-0.08,
                    font=dict(size=14)
                ),

                margin=dict(
                    l=15,
                    r=15,
                    t=40,
                    b=60
                ),

                paper_bgcolor="#FFFFFF"
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                key="premium_collection_chart"
            )

            st.markdown(
                f"**Collected Notebooks:** "
                f":green[{collected:,.0f}]"
            )

            st.markdown(
                f"**Pending Notebooks:** "
                f":orange[{pending:,.0f}]"
            )

            st.markdown(
                f"**Total Expected:** {expected:,.0f}"
            )

        else:

            st.info("No notebook collection data available.")

    # PARAMETER-WISE DOUGHNUT CHARTS

    st.divider()

    st.subheader("Parameter-wise Performance Analysis")

    import plotly.graph_objects as go

    def create_quality_pie(title, score, color, chart_key):

        score = float(score)

        if not np.isfinite(score):

            st.info(f"No valid data for {title}")

            return

        score = max(0.0, min(100.0, score))

        remaining = 100.0 - score

        fig = go.Figure(

            data=[

                go.Pie(

                    labels=[
                        "Achieved Score",
                        "Remaining to 100%"
                    ],

                    values=[
                        score,
                        remaining
                    ],

                    hole=0.65,

                    sort=False,

                    direction="clockwise",

                    rotation=0,

                    marker=dict(

                        colors=[
                            color,
                            "#E2E8F0"
                        ],

                        line=dict(
                            color="#FFFFFF",
                            width=2
                        )

                    ),

                    textinfo="percent",

                    texttemplate="%{percent:.1%}",

                    textposition="inside",

                    textfont=dict(
                        size=13,
                        color="#334155"
                    ),

                    hovertemplate=(
                        "%{label}: %{value:.2f}%"
                        "<extra></extra>"
                    ),

                    showlegend=False

                )

            ]

        )

        fig.update_layout(

            autosize=True,

            height=310,

            margin=dict(
                t=15,
                b=15,
                l=15,
                r=15
            ),

            annotations=[

                dict(

                    text=f"<b>{score:.2f}%</b>",

                    x=0.5,
                    y=0.53,

                    xref="paper",
                    yref="paper",

                    showarrow=False,

                    font=dict(
                        size=27,
                        color=color
                    )

                ),

                dict(

                    text="Achieved",

                    x=0.5,
                    y=0.42,

                    xref="paper",
                    yref="paper",

                    showarrow=False,

                    font=dict(
                        size=12,
                        color="#64748B"
                    )

                )

            ],

            paper_bgcolor="rgba(0,0,0,0)",

            plot_bgcolor="rgba(0,0,0,0)",

            uniformtext_minsize=10,

            uniformtext_mode="hide"

        )

        st.markdown(

            f"### {title}"

        )

        st.plotly_chart(

            fig,

            use_container_width=True,

            key=chart_key,

            config={

                "displayModeBar": True,

                "displaylogo": False,

                "responsive": True

            }

        )

        st.write(
            f"Achieved Score: {score:.2f}%"
        )

        st.write(
            f"Remaining to 100%: {remaining:.2f}%"
        )

    # Display charts in three columns

    col1, col2, col3 = st.columns(3)

    with col1:

        create_quality_pie(

            title="Handwriting",

            score=hw,

            color="#B91C1C",

            chart_key="handwriting_pie_v5"

        )

    with col2:

        create_quality_pie(

            title="Presentation Quality",

            score=pq,

            color="#0F766E",

            chart_key="presentation_pie_v5"

        )

    with col3:

        create_quality_pie(

            title="Split-Up Compliance",

            score=su,

            color="#6D28D9",

            chart_key="splitup_pie_v5"

        )

    st.caption(
        "Coloured segments represent achieved average scores. "
        "Grey segments represent the remaining gap to 100%."
    )

    st.divider()

    st.subheader("Key Academic Insights")

    quality_scores = {
        "Handwriting": hw,
        "Presentation Quality": pq,
        "Split-Up Compliance": su
    }

    best = max(
        quality_scores,
        key=quality_scores.get
    )

    weakest = min(
        quality_scores,
        key=quality_scores.get
    )

    st.success(
        f"Strongest quality parameter: {best} "
        f"({quality_scores[best]:.2f}%)."
    )

    st.warning(
        f"Priority improvement area: {weakest} "
        f"({quality_scores[weakest]:.2f}%)."
    )

    if pending > 0:

        st.info(
            f"{pending:,.0f} notebooks remain pending."
        )


# ==========================================
# 12. GRADE, SECTION, SUBJECT ANALYSIS
# ==========================================

elif page in [

    "Grade Analysis",
    "Section Analysis",
    "Subject Analysis"

]:

    category = page.split()[0]

    st.header(page)

    result = summarise(filtered, category)

    selected_performance_parameter = st.selectbox(
        "Display Performance Parameter",
        ["All Standard Parameters", "Overall Quality"]
        + list(PARAMETERS),
        key="analysis_parameter_dropdown_0"
    )

    parameters = (
        list(PARAMETERS)
        if selected_performance_parameter
        == "All Standard Parameters"
        else [selected_performance_parameter]
    )

    if parameters:

        st.plotly_chart(

            performance_chart(
                result,
                category,
                parameters
            ),

            use_container_width=True

        )

    # GRADE-WISE PIE CHART ANALYSIS
    if category in ["Grade", "Section", "Subject"]:
        from grade_pie_charts import render_grade_pie_charts
        render_grade_pie_charts(
            result,
            category=category,
            context="analysis"
        )

    st.subheader("Detailed Performance Table")

    percentage_dataframe(

        result.round(2),

        use_container_width=True,

        hide_index=True

    )

    ranked = result.sort_values(
        "Overall Quality",
        ascending=False
    )

    if not ranked.empty:

        left, right = st.columns(2)

        left.success(

            f"Highest Overall Quality: "
            f"{ranked.iloc[0][category]} — "
            f"{ranked.iloc[0]['Overall Quality']:.2f}%"

        )

        right.warning(

            f"Lowest Overall Quality: "
            f"{ranked.iloc[-1][category]} — "
            f"{ranked.iloc[-1]['Overall Quality']:.2f}%"

        )


# ==========================================
# 13. DETAILED COMPARISON
# ==========================================

elif page == "Detailed Comparison":

    st.header("Comparative Performance Analytics")

    category = st.selectbox(
        "Compare By",
        ["Grade", "Section", "Subject"]
    )

    result = summarise(filtered, category)

    available = result[category].tolist()

    # Remove duplicate group names
    available = list(dict.fromkeys(available))

    # Natural grade ordering
    def comparison_grade_order(value):

        grade = str(value).strip().upper()

        if grade in ["NUR", "NURSERY", "PRE-NURSERY"]:
            return -3

        if grade in ["K1", "LKG", "KG-1"]:
            return -2

        if grade in ["K2", "UKG", "KG-2"]:
            return -1

        digits = "".join(
            char for char in grade
            if char.isdigit()
        )

        return int(digits) if digits else 999

    if category == "Grade":

        available = sorted(
            available,
            key=comparison_grade_order
        )

    else:

        available = sorted(
            available,
            key=lambda value: str(value).casefold()
        )

    # Create main group dropdown
    group_options = ["All Groups"]

    if len(available) >= 2:

        group_options.append(
            "Custom Comparison"
        )

    group_options += available

    selected_group_choice = st.selectbox(

        "Select Groups to Compare",

        group_options,

        key=f"detailed_group_dropdown_{category}"
    )

    # ==========================================
    # OPTION 1: ALL GROUPS
    # ==========================================

    if selected_group_choice == "All Groups":

        selected = available

    # ==========================================
    # OPTION 2: CUSTOM GROUP COMPARISON
    # ==========================================

    elif selected_group_choice == "Custom Comparison":

        number_of_groups = st.selectbox(
            "Number of Groups to Compare",
            list(range(2, len(available) + 1)),
            key=f"comparison_group_count_{category}"
        )

        selected = []

        for index in range(number_of_groups):

            remaining_groups = [
                group for group in available
                if group not in selected
            ]

            chosen_group = st.selectbox(
                f"Select {category} {index + 1}",
                remaining_groups,
                key=(
                    f"comparison_custom_group_"
                    f"{category}_{index}"
                )
            )

            selected.append(chosen_group)

    # ==========================================
    # OPTION 3: SINGLE GROUP
    # ==========================================

    else:

        selected = [selected_group_choice]

    comparison = result[
        result[category].isin(selected)
    ]

    if not comparison.empty:

        selected_comparison_parameter = st.selectbox(
            "Display Performance Parameter",
            ["All Standard Parameters", "Overall Quality"]
            + list(PARAMETERS),
            key="detailed_comparison_bar_parameter"
        )

        comparison_parameters = (
            list(PARAMETERS)
            if selected_comparison_parameter
            == "All Standard Parameters"
            else [selected_comparison_parameter]
        )

        st.plotly_chart(

            performance_chart(
                comparison,
                category,
                comparison_parameters
            ),

            use_container_width=True

        )

        from grade_pie_charts import render_grade_pie_charts
        render_grade_pie_charts(
            comparison,
            category=category,
            context="comparison",
            show_group_selector=False
        )

        percentage_dataframe(
            comparison.round(2),
            hide_index=True,
            use_container_width=True
        )

    else:

        st.info("Select groups to compare.")


# ==========================================
# 14. PERFORMANCE HEATMAP
# ==========================================

elif page == "Performance Heatmap":

    st.header("Grade vs Subject Heatmap")

    parameter = st.selectbox(
        "Performance Parameter",
        PARAMETERS + ["Overall Quality"]
    )

    if parameter == "Collection":

        pivot_data = filtered.groupby(
            ["Grade", "Subject"],
            as_index=False
        )[[
            "Notebooks Collected",
            "Total Strength"
        ]].sum()

        pivot_data["Collection"] = np.where(

            pivot_data["Total Strength"] > 0,

            100 * pivot_data["Notebooks Collected"] /
            pivot_data["Total Strength"],

            np.nan

        )

    else:

        pivot_data = filtered

    matrix = pivot_data.pivot_table(

        index="Grade",

        columns="Subject",

        values=parameter,

        aggfunc="mean"

    )

    matrix = matrix.reindex(
        sort_grades(matrix.index.tolist())
    )

    if matrix.empty:

        st.info(
            "Insufficient data for this heatmap."
        )

    else:

        fig = px.imshow(

            matrix,

            text_auto=".1f",

            color_continuous_scale="RdYlGn",

            zmin=0,

            zmax=100,

            aspect="auto",

            title=f"{parameter} Performance (%)"

        )

        def apply_contrast_heatmap(fig):

            import plotly.graph_objects as go

            fig = go.Figure(fig)

            colorscale = [

                # Critical: 0-33%
                [0.00, "#B91C1C"],
                [0.33, "#B91C1C"],

                # Needs improvement: 33-50%
                [0.33, "#C2410C"],
                [0.50, "#C2410C"],

                # Developing: 50-65%
                [0.50, "#6D28D9"],
                [0.65, "#6D28D9"],

                # Good: 65-80%
                [0.65, "#1D4ED8"],
                [0.80, "#1D4ED8"],

                # Excellent: 80-100%
                [0.80, "#047857"],
                [1.00, "#047857"]
            ]

            for trace in fig.data:

                if trace.type == "heatmap":

                    trace.update(

                        coloraxis=None,

                        colorscale=colorscale,

                        zmin=0,
                        zmax=100,

                        # Separate individual cells
                        xgap=3,
                        ygap=3,

                        # Clear percentage labels
                        texttemplate="%{z:.1f}%",

                        textfont=dict(
                            size=12,
                            color="#FFFFFF"
                        ),

                        showscale=True,

                        colorbar=dict(

                            title=dict(
                                text="Performance (%)",
                                font=dict(size=13)
                            ),

                            tickvals=[
                                16.5,
                                41.5,
                                57.5,
                                72.5,
                                90
                            ],

                            ticktext=[
                                "0–<33 Critical",
                                "33–<50 Improve",
                                "50–<65 Developing",
                                "65–<80 Good",
                                "80–100 Excellent"
                            ],

                            thickness=20,
                            len=0.85
                        ),

                        hoverongaps=False,

                        hovertemplate=(
                            "<b>%{y} | %{x}</b><br>"
                            "Performance: %{z:.2f}%"
                            "<extra></extra>"
                        )
                    )

            fig.update_layout(

                height=max(fig.layout.height or 0, 570),

                paper_bgcolor="#FFFFFF",

                # Blank cells
                plot_bgcolor="#E9EDF3",

                font=dict(
                    family="Arial",
                    size=13,
                    color="#172554"
                ),

                title_font=dict(
                    size=21,
                    color="#172554"
                ),

                margin=dict(
                    l=85,
                    r=40,
                    t=70,
                    b=85
                )
            )

            fig.update_xaxes(
                showgrid=False,
                zeroline=False,
                tickangle=-30,
                tickfont=dict(size=12)
            )

            fig.update_yaxes(
                showgrid=False,
                zeroline=False,
                tickfont=dict(size=12)
            )

            return fig

        st.plotly_chart(
            apply_contrast_heatmap(fig),
            use_container_width=True
        )

        st.caption(
            "Blank cells indicate missing or "
            "non-applicable combinations."
        )


# ==========================================
# 15. RANKINGS
# ==========================================

elif page == "Rankings":

    st.html("""
<div style="
    background:linear-gradient(
        135deg,#32145F,#6D28D9,#B76E79
    );
    padding:25px;
    border-radius:15px;
    border-bottom:4px solid #D4AF37;
    margin-bottom:20px;
    box-shadow:0 5px 15px rgba(0,0,0,0.12);
">
    <div style="
        font-size:30px;
        font-weight:800;
        color:#FFFFFF;">
        🏆 Academic Performance Rankings
    </div>
    <div style="
        color:#F5E6FF;
        font-size:15px;
        margin-top:6px;">
        Performance Excellence & Improvement Analysis
    </div>
</div>
""")

    category = st.selectbox(

        "Ranking Category",

        ["Grade", "Section", "Subject"]

    )

    parameter = st.selectbox(

        "Rank By",

        PARAMETERS + ["Overall Quality"]

    )

    result = summarise(
        filtered,
        category
    ).dropna(
        subset=[parameter]
    )

    result = result.sort_values(

        parameter,

        ascending=False

    )

    result["Rank"] = result[parameter].rank(

        method="min",

        ascending=False

    ).astype(int)

    result["Performance Level"] = (
        result[parameter].apply(classify)
    )

    # PREMIUM ACADEMIC RANKING TABLES
    from premium_rankings import render_premium_rankings
    render_premium_rankings(result, category, parameter)

    # HIGH-CONTRAST RANKING GRAPH

    import plotly.graph_objects as go

    def ranking_colour(score):

        if score >= 90:
            return "#065F46"

        elif score >= 80:
            return "#2563EB"

        elif score >= 70:
            return "#7C3AED"

        elif score >= 50:
            return "#EA580C"

        else:
            return "#DC2626"

    bar_colours = [
        ranking_colour(score)
        for score in result[parameter]
    ]

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=result[parameter],
            y=result[category],
            orientation="h",

            marker=dict(
                color=bar_colours,
                line=dict(
                    color="#FFFFFF",
                    width=1
                )
            ),

            text=[
                f"{score:.2f}%"
                for score in result[parameter]
            ],

            textposition="outside",

            textfont=dict(
                size=14
            ),

            cliponaxis=False,

            customdata=result["Rank"],

            hovertemplate=(
                "Rank: %{customdata}<br>"
                + category + ": %{y}<br>"
                + parameter + ": %{x:.2f}%"
                + "<extra></extra>"
            ),

            showlegend=False
        )
    )

    # Add performance colour legend
    legend_items = [
        ("Excellent (90-100%)", "#065F46"),
        ("Very Good (80-90%)", "#2563EB"),
        ("Good (70-80%)", "#7C3AED"),
        ("Needs Improvement (50-70%)", "#EA580C"),
        ("Critical (Below 50%)", "#DC2626")
    ]

    for label, colour in legend_items:

        fig.add_trace(
            go.Bar(
                x=[None],
                y=[None],
                name=label,
                marker_color=colour,
                orientation="h",
                showlegend=True,
                hoverinfo="skip"
            )
        )

    fig.update_layout(

        title=dict(
            text=f"{category}-wise {parameter} Ranking",
            font=dict(size=23),
            x=0.5
        ),

        template="plotly_white",

        height=max(450, len(result) * 42 + 180),

        bargap=0.25,

        font=dict(
            size=14
        ),

        xaxis=dict(
            title=f"{parameter} (%)",
            range=[0, 112],
            tickvals=[0, 20, 40, 60, 80, 100],
            ticksuffix="%",
            showgrid=True,
            gridcolor="#E2E8F0"
        ),

        yaxis=dict(
            title=category,
            categoryorder="array",
            categoryarray=result[category].tolist(),
            autorange="reversed"
        ),

        legend=dict(
            orientation="h",
            y=-0.18,
            x=0.5,
            xanchor="center"
        ),

        margin=dict(
            l=80,
            r=80,
            t=80,
            b=120
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# 16. SMART ACADEMIC INSIGHTS
# ==========================================

elif page == "Smart Insights":

    st.header("Smart Academic Intelligence")

    achieved = int(

        (scores["Score"] >= benchmark).sum()

    )

    below = int(

        (scores["Score"] < benchmark).sum()

    )

    a, b, c = st.columns(3)

    a.metric("Parameters Meeting Target", achieved)

    b.metric("Parameters Below Target", below)

    c.metric("Pending Notebooks", f"{pending:,.0f}")

    st.subheader("Performance Gap Analysis")

    import math
    import plotly.graph_objects as insight_go

    # Preserve original academic scores
    insight_scores = {
        "Handwriting": hw,
        "Presentation Quality": pq,
        "Split-Up Compliance": su,
        "Collection": collection_rate
    }

    insight_colours = {
        "Handwriting": "#2563EB",
        "Presentation Quality": "#0F766E",
        "Split-Up Compliance": "#D97706",
        "Collection": "#7C3AED"
    }

    def valid_insight_score(value):

        try:
            value = float(value)

            if math.isfinite(value) and 0 <= value <= 100:
                return value

        except (TypeError, ValueError):
            pass

        return None

    valid_scores = {
        name: valid_insight_score(score)
        for name, score in insight_scores.items()
    }

    available_scores = {
        name: score
        for name, score in valid_scores.items()
        if score is not None
    }

    achieved_count = sum(
        score >= benchmark
        for score in available_scores.values()
    )

    pending_count = sum(
        score < benchmark
        for score in available_scores.values()
    )

    # ==========================================
    # PREMIUM HEADER
    # ==========================================

    st.markdown(
        '<div style="background:linear-gradient('
        '135deg,#0C2336,#0F4C5C);'
        'padding:25px;border-radius:16px;'
        'margin:12px 0;color:white;">'

        '<div style="font-size:24px;'
        'font-weight:700;color:#FFFFFF;">'
        'Academic Intelligence Centre</div>'

        '<div style="font-size:14px;'
        'color:#A7F3D0;margin-top:8px;">'
        'Benchmark Analysis and Academic Improvement'
        '</div>'

        '</div>',

        unsafe_allow_html=True
    )

    # ==========================================
    # SUMMARY KPI CARDS
    # ==========================================

    summary_columns = st.columns(3)

    summary_values = [
        (
            "Academic Benchmark",
            f"{benchmark:.0f}%",
            "#2563EB"
        ),
        (
            "Parameters Meeting Target",
            f"{achieved_count}/{len(available_scores)}",
            "#059669"
        ),
        (
            "Parameters Below Target",
            str(pending_count),
            "#DC2626"
        )
    ]

    for column, item in zip(
        summary_columns,
        summary_values
    ):

        label, value, colour = item

        with column:

            st.markdown(
                f'<div style="background:#F0F5F9;'
                f'border-left:5px solid {colour};'
                f'border-radius:12px;padding:18px;'
                f'min-height:120px;">'

                f'<div style="color:#475569;'
                f'font-size:13px;">'
                f'{label}</div>'

                f'<div style="color:{colour};'
                f'font-size:30px;font-weight:700;'
                f'margin-top:10px;">'
                f'{value}</div>'

                f'</div>',

                unsafe_allow_html=True
            )

    st.markdown("### Parameter-wise Performance Intelligence")

    # ==========================================
    # INDIVIDUAL PARAMETER CARDS
    # ==========================================

    cards = st.columns(4)

    for column, parameter in zip(
        cards,
        valid_scores
    ):

        score = valid_scores[parameter]

        colour = insight_colours[parameter]

        with column:

            if score is None:

                st.info(f"{parameter}: No data available.")
                continue

            gap = benchmark - score

            if gap > 0:

                status = f"{gap:.2f} pp below target"
                status_colour = "#DC2626"

            else:

                status = "Benchmark achieved"
                status_colour = "#059669"

            st.markdown(
                f'<div style="background:#F8FAFC;'
                f'border:1px solid #CBD5E1;'
                f'border-top:5px solid {colour};'
                f'border-radius:12px;padding:15px;'
                f'min-height:155px;">'

                f'<div style="color:#334155;'
                f'font-size:14px;font-weight:600;'
                f'min-height:42px;">'
                f'{parameter}</div>'

                f'<div style="color:{colour};'
                f'font-size:28px;font-weight:700;">'
                f'{score:.2f}%</div>'

                f'<div style="height:8px;'
                f'background:#E2E8F0;'
                f'border-radius:10px;margin:12px 0;">'

                f'<div style="height:8px;'
                f'width:{score}%;'
                f'background:{colour};'
                f'border-radius:10px;"></div>'

                f'</div>'

                f'<div style="color:{status_colour};'
                f'font-size:12px;font-weight:600;">'
                f'{status}</div>'

                f'</div>',

                unsafe_allow_html=True
            )

    # ==========================================
    # BENCHMARK COMPARISON CHART
    # ==========================================

    if available_scores:

        chart_names = list(available_scores.keys())

        chart_values = list(available_scores.values())

        chart_colours = [
            "#059669" if value >= benchmark
            else "#DC2626"
            for value in chart_values
        ]

        fig_insight = insight_go.Figure()

        fig_insight.add_trace(
            insight_go.Bar(
                y=chart_names,
                x=chart_values,
                orientation="h",
                marker=dict(
                    color=chart_colours
                ),
                text=[
                    f"{value:.2f}%"
                    for value in chart_values
                ],
                textposition="auto",
                hovertemplate=(
                    "%{y}: %{x:.2f}%"
                    "<extra></extra>"
                )
            )
        )

        fig_insight.add_vline(
            x=float(benchmark),
            line_width=3,
            line_dash="dash",
            line_color="#172554",
            annotation_text=(
                f"Target: {benchmark:.0f}%"
            ),
            annotation_position="top left"
        )

        fig_insight.update_layout(
            title="Academic Performance vs Benchmark",
            height=350,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#F1F5F9",

            xaxis=dict(
                range=[0, 105],
                ticksuffix="%",
                showgrid=True,
                gridcolor="#E2E8F0"
            ),

            yaxis=dict(
                autorange="reversed"
            ),

            font=dict(
                family="Arial",
                size=13,
                color="#172554"
            ),

            margin=dict(
                l=30,
                r=25,
                t=70,
                b=35
            )
        )

        st.plotly_chart(
            fig_insight,
            use_container_width=True,
            key="premium_smart_benchmark_chart"
        )

    else:

        st.info("No valid performance data available.")

    st.divider()

    st.subheader(
        "Performance Leaders and Intervention Priorities"
    )

    insight_category = st.selectbox(
        "Analyse Performance By",
        ["Grade", "Section", "Subject"],
        key="premium_insight_category"
    )

    insight_ranking = summarise(
        filtered,
        insight_category
    ).copy()

    insight_ranking["Overall Quality"] = pd.to_numeric(
        insight_ranking["Overall Quality"],
        errors="coerce"
    )

    insight_ranking = insight_ranking[
        insight_ranking["Overall Quality"].between(
            0, 100
        )
    ]

    rank_columns = st.columns(2)

    with rank_columns[0]:

        st.markdown("#### Top 5 Performers")

        top_groups = insight_ranking.nlargest(
            5,
            "Overall Quality"
        )[
            [insight_category, "Overall Quality"]
        ].copy()

        top_groups["Overall Quality"] = (
            top_groups["Overall Quality"]
            .map(lambda v: f"{v:.2f}%")
        )

        st.dataframe(
            top_groups,
            use_container_width=True,
            hide_index=True
        )

    with rank_columns[1]:

        st.markdown("#### Groups Below Benchmark")

        weak_groups = insight_ranking[
            insight_ranking["Overall Quality"]
            < benchmark
        ].nsmallest(
            5,
            "Overall Quality"
        )[
            [insight_category, "Overall Quality"]
        ].copy()

        weak_groups["Benchmark Gap (pp)"] = (
            benchmark - weak_groups["Overall Quality"]
        ).round(2)

        weak_groups["Overall Quality"] = (
            weak_groups["Overall Quality"]
            .map(lambda v: f"{v:.2f}%")
        )

        if weak_groups.empty:

            st.info(
                "No groups with available scores "
                "are below the benchmark."
            )

        else:

            st.dataframe(
                weak_groups,
                use_container_width=True,
                hide_index=True
            )

    # ==========================================
    # SMART ACADEMIC ACTION PLAN
    # ==========================================

    st.divider()

    st.subheader(
        "Recommended Academic Interventions"
    )

    recommendations = {
        "Handwriting": (
            "Introduce handwriting practice and "
            "periodic notebook quality reviews."
        ),

        "Presentation Quality": (
            "Standardise notebook presentation and "
            "correction guidelines across departments."
        ),

        "Split-Up Compliance": (
            "Review lesson-plan alignment and "
            "conduct split-up compliance checks."
        ),

        "Collection": (
            "Follow up on pending notebooks with "
            "the concerned departments."
        )
    }

    priority_items = sorted(

        [
            (benchmark - score, parameter, score)

            for parameter, score
            in available_scores.items()

            if score < benchmark
        ],

        reverse=True
    )

    for number, item in enumerate(
        priority_items,
        start=1
    ):

        gap, parameter, score = item

        priority = "High Priority" if number == 1 else (
            "Follow-up Required"
        )

        action_colour = (
            "#DC2626" if number == 1
            else "#D97706"
        )

        st.markdown(
            f'<div style="background:#FFFFFF;'
            f'border:1px solid #E2E8F0;'
            f'border-left:5px solid {action_colour};'
            f'border-radius:12px;padding:20px;'
            f'margin-bottom:12px;">'

            f'<div style="font-size:17px;'
            f'font-weight:700;color:#172554;">'
            f'{parameter}</div>'

            f'<div style="font-size:13px;'
            f'font-weight:600;color:{action_colour};'
            f'margin:8px 0;">'
            f'{priority} | {gap:.2f} pp below target'
            f'</div>'

            f'<div style="color:#334155;'
            f'font-size:14px;">'
            f'{recommendations[parameter]}</div>'

            f'</div>',

            unsafe_allow_html=True
        )

    if available_scores and not priority_items:

        st.success(
            "All available performance parameters "
            "meet the selected benchmark."
        )

    if not available_scores:

        st.info(
            "Insufficient data for academic recommendations."
        )


# ==========================================
# 17. DATA EXPLORER
# ==========================================

elif page == "Data Explorer":

    st.header("Interactive Academic Data Explorer")

    percentage_dataframe(

        filtered.round(2),

        use_container_width=True,

        hide_index=True

    )

    index = st.selectbox(

        "Pivot Table Rows",

        ["Grade", "Section", "Subject"]

    )

    columns = st.selectbox(

        "Pivot Table Columns",

        [
            col for col in
            ["Grade", "Section", "Subject"]
            if col != index
        ]

    )

    parameter = st.selectbox(

        "Pivot Table Value",

        QUALITY + ["Overall Quality"]

    )

    pivot = filtered.pivot_table(

        index=index,

        columns=columns,

        values=parameter,

        aggfunc="mean"

    )

    st.subheader("Dynamic Pivot Table")

    percentage_dataframe(

        pivot.round(2),

        use_container_width=True

    )


# ==========================================
# 18. REPORTS AND DOWNLOADS
# ==========================================

elif page == "Reports & Downloads":

    st.header("Academic Reports Centre")

    percentage_dataframe(

        filtered.round(2),

        use_container_width=True,

        hide_index=True

    )

    st.download_button(

        "Download Filtered CSV Report",

        filtered.to_csv(index=False).encode("utf-8"),

        file_name="POMT_Filtered_Report.csv",

        mime="text/csv"

    )

    buffer = io.BytesIO()

    with pd.ExcelWriter(

        buffer,

        engine="openpyxl"

    ) as writer:

        filtered.to_excel(

            writer,

            sheet_name="Observation Records",

            index=False

        )

        for category in [

            "Grade",

            "Section",

            "Subject"

        ]:

            summarise(

                filtered,

                category

            ).round(2).to_excel(

                writer,

                sheet_name=f"{category} Analysis",

                index=False

            )

        scores.to_excel(

            writer,

            sheet_name="Benchmark Analysis",

            index=False

        )

        pd.DataFrame({

            "Filter": [

                "Grades",

                "Sections",

                "Subjects",

                "Benchmark"

            ],

            "Selection": [

                ", ".join(grades),

                ", ".join(sections),

                ", ".join(subjects),

                str(benchmark)

            ]

        }).to_excel(

            writer,

            sheet_name="Applied Filters",

            index=False

        )

    st.download_button(

        "Download Complete Excel Report",

        data=buffer.getvalue(),

        file_name="POMT_Executive_Report.xlsx",

        mime=(
            "application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet"
        )

    )


# ==========================================
# 19. FOOTER
# ==========================================

st.divider()

st.caption(

    "Calculation methodology: Collection compliance = "
    "total collected notebooks / total expected notebooks. "
    "Quality parameters use unweighted record averages. "
    "Overall quality is the mean of the three quality parameters. "
    "pp = percentage points."

)

st.caption(

    "POMT Academic Intelligence Dashboard 6.0 | "
    "Developed by Shubham Srivastava"

)

# PREMIUM SIDEBAR FOOTER
render_sidebar_footer()
