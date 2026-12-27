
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
st.sidebar.caption("Academic Intelligence Dashboard 5.0")

mode = st.sidebar.radio(
    "Data access",
    ["Public Demo", "Official School Dashboard"]
)

if mode == "Public Demo":

    df = demo_dataset()

else:

    try:
        expected_password = st.secrets.get("dashboard_password", "")
    except Exception:
        expected_password = ""

    if not expected_password:
        st.warning(
            "Configure dashboard_password in Streamlit Secrets "
            "to enable official school data."
        )
        st.stop()

    if not st.session_state.get("authenticated", False):

        password = st.text_input(
            "Dashboard password",
            type="password"
        )

        if st.button("Sign in"):

            if hmac.compare_digest(
                password,
                str(expected_password)
            ):
                st.session_state.authenticated = True
                st.rerun()

            else:
                st.error("Incorrect password.")

        st.stop()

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

grades = st.sidebar.multiselect(
    "Grades",
    grade_options,
    default=grade_options,
    key="grade_filter"
)

sections = st.sidebar.multiselect(
    "Sections",
    section_options,
    default=section_options,
    key="section_filter"
)

subjects = st.sidebar.multiselect(
    "Subjects",
    subject_options,
    default=subject_options,
    key="subject_filter"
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

    data = arrange_grade_order(data)
    import pandas as pd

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

if school_images:

    with Image.open(school_images[0]) as original:

        image = ImageOps.exif_transpose(
            original
        ).convert("RGB")

        cropped_image = ImageOps.fit(

            image,

            (1400, 400),

            method=Image.Resampling.LANCZOS,

            centering=(0.5, 0.43)

        )

    st.image(
        cropped_image,
        use_container_width=True
    )

# School name

st.markdown(
    '<div class="school-name">'
    'Open Minds A Birla School, Kankarbagh, Patna'
    '</div>',
    unsafe_allow_html=True
)

# Golden separator

st.markdown(
    '<div class="gold-line"></div>',
    unsafe_allow_html=True
)

# Dashboard heading

st.markdown(
    '<div class="dashboard-heading">'
    'POMT NOTEBOOK OBSERVATION ANALYSIS'
    '</div>',
    unsafe_allow_html=True
)

# Keep demonstration status visible in sidebar

if mode == "Public Demo":

    st.sidebar.caption("Data source: Synthetic demo")

st.divider()


# ==========================================
# 11. EXECUTIVE OVERVIEW
# ==========================================

if page == "Executive Overview":

    st.header("Executive Performance Summary")

    a, b, c, d = st.columns(4)

    a.metric("Expected Notebooks", f"{expected:,.0f}")

    b.metric("Collected Notebooks", f"{collected:,.0f}")

    c.metric("Pending Notebooks", f"{pending:,.0f}")

    d.metric(
        "Collection Compliance",
        f"{collection_rate:.2f}%",
        delta=f"{collection_rate-benchmark:.2f} pp"
    )

    a, b, c, d = st.columns(4)

    a.metric("Handwriting", f"{hw:.2f}%")

    b.metric("Presentation Quality", f"{pq:.2f}%")

    c.metric("Split-Up Compliance", f"{su:.2f}%")

    d.metric(
        "Overall Quality",
        f"{overall:.2f}%",
        delta=f"{overall-benchmark:.2f} pp"
    )

    st.divider()

    left, right = st.columns([2, 1])

    with left:

        scores["Status"] = np.where(

            scores["Score"].isna(),
            "Unavailable",

            np.where(
                scores["Score"] >= benchmark,
                "Achieved",
                "Below Target"
            )

        )

        fig = px.bar(

            scores,

            x="Parameter",

            y="Score",

            text="Score",

            color="Status",

            color_discrete_map={

                "Achieved": "#16A34A",
                "Below Target": "#DC2626",
                "Unavailable": "#94A3B8"

            },

            title="Performance Against Benchmark"

        )

        fig.update_traces(
            texttemplate="%{text:.1f}%"
        )

        fig.add_hline(
            y=benchmark,
            line_dash="dash",
            annotation_text="Benchmark"
        )

        fig.update_yaxes(range=[0, 105])

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        if expected > 0:

            fig = px.pie(

                names=["Collected", "Pending"],

                values=[collected, pending],

                hole=0.65,

                color_discrete_sequence=[
                    "#2563EB", "#CBD5E1"
                ],

                title="Notebook Collection"

            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )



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

    parameters = st.multiselect(

        "Display Performance Parameters",

        PARAMETERS,

        default=PARAMETERS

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

    selected = st.multiselect(

        "Select Groups to Compare",

        available,

        default=available[:2]

    )

    comparison = result[
        result[category].isin(selected)
    ]

    if not comparison.empty:

        st.plotly_chart(

            performance_chart(
                comparison,
                category,
                PARAMETERS
            ),

            use_container_width=True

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

        st.plotly_chart(
            fig,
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

    st.header("Academic Performance Rankings")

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

    left, right = st.columns(2)

    with left:

        st.subheader("Top 5 Performers")

        percentage_dataframe(

            result.head(5)[[

                "Rank",
                category,
                parameter,
                "Performance Level"

            ]].round(2),

            hide_index=True

        )

    with right:

        st.subheader("Bottom 5 Performers")

        percentage_dataframe(

            result.tail(5)[[

                "Rank",
                category,
                parameter,
                "Performance Level"

            ]].round(2),

            hide_index=True

        )

    fig = px.bar(

        result,

        x=parameter,

        y=category,

        orientation="h",

        color=parameter,

        color_continuous_scale="RdYlGn",

        range_color=[0, 100]

    )

    fig.update_yaxes(
        autorange="reversed"
    )

    fig.update_xaxes(
        range=[0, 100]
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

    for _, row in scores.iterrows():

        score = row["Score"]

        parameter = row["Parameter"]

        if pd.isna(score):

            st.info(f"{parameter}: unavailable.")

            continue

        gap = benchmark - score

        if gap > 0:

            st.warning(

                f"{parameter}: {score:.2f}% — "
                f"{gap:.2f} percentage points "
                "below the benchmark."

            )

        else:

            st.success(

                f"{parameter}: {score:.2f}% — "
                "benchmark achieved."

            )

        st.progress(
            min(max(float(score) / 100, 0.0), 1.0)
        )

    st.subheader("Recommended Academic Interventions")

    if hw < benchmark:

        st.write(
            "• Introduce handwriting practice "
            "and periodic notebook reviews."
        )

    if pq < benchmark:

        st.write(
            "• Standardise notebook presentation "
            "and correction guidelines."
        )

    if su < benchmark:

        st.write(
            "• Review lesson-plan alignment and "
            "conduct split-up compliance checks."
        )

    if collection_rate < benchmark:

        st.write(
            "• Follow up on pending notebooks "
            "with the concerned departments."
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

    "POMT Academic Intelligence Dashboard 5.0 | "
    "Developed by Shubham Srivastava"

)
