
import streamlit as st
import pandas as pd
import plotly.express as px
import io
import re

st.set_page_config(
    page_title="POMT Academic Analytics",
    page_icon="📊",
    layout="wide"
)

@st.cache_data
def load_data():
    return pd.read_csv("cleaned_pomt_notebook_analysis.csv")

df = load_data()

metrics = [
    "Handwriting",
    "Presentation Quality",
    "Split-Up Compliance"
]

for col in metrics:
    df[col] = pd.to_numeric(df[col], errors="coerce") * 100

def grade_order(g):
    if g == "NUR":
        return 0
    if g == "K1":
        return 1
    if g == "K2":
        return 2
    n = re.search(r"\d+", str(g))
    return int(n.group()) + 2 if n else 99

grades = sorted(df["Grade"].dropna().unique(), key=grade_order)
sections = sorted(df["Section"].dropna().unique())
subjects = sorted(df["Subject"].dropna().unique())

st.sidebar.header("Dashboard Filters")

def choose(label, options, key):
    all_selected = st.sidebar.checkbox(
        "All " + label, True, key=key+"_all"
    )
    if all_selected:
        return options
    return st.sidebar.multiselect(
        label, options, key=key
    )

sg = choose("Grades", grades, "grades")
ss = choose("Sections", sections, "sections")
su = choose("Subjects", subjects, "subjects")

target = st.sidebar.slider(
    "Performance Benchmark (%)", 0, 100, 80
)

f = df[
    df["Grade"].isin(sg) &
    df["Section"].isin(ss) &
    df["Subject"].isin(su)
].copy()

from pathlib import Path

import base64

image_path = Path(__file__).parent / "omk-building-og.jpg"

encoded_image = base64.b64encode(
    image_path.read_bytes()
).decode()

st.markdown(f"""
<style>

.school-banner {{
    background-image: url("data:image/jpeg;base64,{encoded_image}");
    background-size: contain;
    background-position: center;
    background-repeat: no-repeat;
    background-color: white;
    width: 100%;
    aspect-ratio: 1200 / 630;
    border-radius: 15px;
    border-bottom: 5px solid #D4AF37;
    box-shadow: 0 5px 18px rgba(0,0,0,0.12);
}}

.school-header {{
    text-align: center;
    padding: 25px 10px;
    margin-bottom: 20px;
}}

.school-name {{
    color: #1F4E78;
    font-size: clamp(24px, 4vw, 38px);
    font-weight: 800;
    letter-spacing: 1px;
}}

.school-location {{
    color: #C69214;
    font-size: 24px;
    font-weight: 700;
    letter-spacing: 5px;
    margin-top: 8px;
}}

.dashboard-heading {{
    color: #1F4E78;
    font-size: clamp(20px, 3vw, 30px);
    font-weight: 700;
    margin-top: 20px;
    padding-top: 20px;
    border-top: 3px solid #D4AF37;
}}

.dashboard-subtitle {{
    color: #64748B;
    font-size: 18px;
    margin-top: 10px;
}}
</style>

<div class="school-banner"></div>
<div class="school-header">
    <div class="school-name">
        OPEN MINDS – A BIRLA SCHOOL
    </div>
    <div class="school-location">
        KANKARBAGH
    </div>
    <div class="dashboard-heading">
        POST MID-TERM NOTEBOOK OBSERVATION
    </div>
    <div class="dashboard-subtitle">
        Academic Performance &amp; Analytics Dashboard
    </div>
</div>
""", unsafe_allow_html=True)


if f.empty:
    st.warning("Please select valid filters.")
    st.stop()

colors = {
    "Handwriting": "#2563EB",
    "Presentation Quality": "#0D9488",
    "Split-Up Compliance": "#F59E0B",
    "Collection": "#8B5CF6"
}

def aggregate(data, groups):
    a = data.groupby(groups).agg({
        "Handwriting": "mean",
        "Presentation Quality": "mean",
        "Split-Up Compliance": "mean",
        "Notebooks Collected": "sum",
        "Total Strength": "sum"
    }).reset_index()

    a["Collection"] = (
        100 * a["Notebooks Collected"] /
        a["Total Strength"].replace(0, float("nan"))
    )

    a["Overall Quality"] = a[metrics].mean(
        axis=1, skipna=False
    )

    return a

all_metrics = metrics + ["Collection"]

selected_metrics = st.sidebar.multiselect(
    "Display Parameters",
    all_metrics,
    default=all_metrics
)

if not selected_metrics:
    st.warning("Select at least one parameter.")
    st.stop()

def bar_chart(data, dimension, title, key):
    a = aggregate(data, [dimension])

    if dimension == "Grade":
        a = a.sort_values(
            "Grade", key=lambda x: x.map(grade_order)
        )

    m = a.melt(
        id_vars=dimension,
        value_vars=selected_metrics,
        var_name="Parameter",
        value_name="Percentage"
    )

    fig = px.bar(
        m,
        x=dimension,
        y="Percentage",
        color="Parameter",
        barmode="group",
        text_auto=".1f",
        title=title,
        color_discrete_map=colors,
        template="plotly_white"
    )

    fig.add_hline(
        y=target,
        line_dash="dash",
        line_color="red",
        annotation_text=f"Target {target}%"
    )

    fig.update_layout(
        height=500,
        yaxis_ticksuffix="%",
        legend_title_text="",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=key
    )

    st.dataframe(
        a.round(2),
        use_container_width=True,
        hide_index=True
    )

    rank = a.dropna(
        subset=["Overall Quality"]
    ).sort_values("Overall Quality", ascending=False)

    if not rank.empty:
        c1, c2 = st.columns(2)

        c1.metric(
            "Highest Overall Quality",
            str(rank.iloc[0][dimension]),
            f"{rank.iloc[0]['Overall Quality']:.1f}%",
            delta_color="off"
        )

        c2.metric(
            "Lowest Overall Quality",
            str(rank.iloc[-1][dimension]),
            f"{rank.iloc[-1]['Overall Quality']:.1f}%",
            delta_color="off"
        )


# ADVANCED_PIE_BAR_ANALYSIS_START

def detailed_visual_analysis(data, dimension, key):

    st.divider()
    st.subheader(f"Comprehensive {dimension}-wise Analysis")

    summary = aggregate(data, [dimension])

    if dimension == "Grade":
        summary = summary.sort_values(
            "Grade",
            key=lambda x: x.map(grade_order)
        )

    if summary.empty:
        st.info("No data available for selected filters.")
        return

    parameter = st.selectbox(
        "Select Performance Parameter",
        all_metrics + ["Overall Quality"],
        key=f"{key}_parameter"
    )

    chart_data = summary.dropna(subset=[parameter])

    # INTERACTIVE BAR GRAPH

    st.markdown("### Comparative Performance Bar Graph")

    fig_bar = px.bar(
        chart_data,
        x=dimension,
        y=parameter,
        text_auto=".1f",
        title=f"{dimension}-wise {parameter}",
        color_discrete_sequence=["#2563EB"]
    )

    fig_bar.add_hline(
        y=target,
        line_dash="dash",
        line_color="red",
        annotation_text=f"Benchmark: {target}%"
    )

    fig_bar.update_traces(
        textposition="outside",
        textfont=dict(size=17),
        hovertemplate="%{x}<br>Score: %{y:.2f}%"
    )

    fig_bar.update_layout(
        height=580,
        font=dict(size=17),
        title_font=dict(size=25),
        xaxis_tickfont=dict(size=15),
        yaxis_tickfont=dict(size=15),
        yaxis_ticksuffix="%",
        yaxis_range=[0, max(110, chart_data[parameter].max() + 10)]
        if not chart_data.empty else [0, 110],
        hovermode="closest"
    )

    st.plotly_chart(
        fig_bar,
        use_container_width=True,
        key=f"{key}_advanced_bar",
        config={
            "displayModeBar": True,
            "displaylogo": False,
            "scrollZoom": True
        }
    )

    # PIE CHARTS

    st.markdown("### Notebook Collection Distribution")

    left, right = st.columns(2)

    with left:

        collected_data = summary[
            summary["Notebooks Collected"] > 0
        ]

        if not collected_data.empty:

            fig_pie = px.pie(
                collected_data,
                names=dimension,
                values="Notebooks Collected",
                title=f"Collected Notebooks by {dimension}",
                hole=0.35
            )

            fig_pie.update_traces(
                textposition="inside",
                textinfo="percent+label",
                textfont_size=15,
                pull=[0.02] * len(collected_data)
            )

            fig_pie.update_layout(
                height=520,
                font=dict(size=16),
                title_font=dict(size=22)
            )

            st.plotly_chart(
                fig_pie,
                use_container_width=True,
                key=f"{key}_distribution_pie"
            )

    with right:

        collected = summary["Notebooks Collected"].sum()
        expected = summary["Total Strength"].sum()
        remaining = expected - collected

        if expected > 0 and remaining >= 0:

            fig_status = px.pie(
                names=["Collected", "Not Collected"],
                values=[collected, remaining],
                hole=0.55,
                title="Collection Compliance",
                color_discrete_sequence=[
                    "#0D9488", "#EF4444"
                ]
            )

            fig_status.update_traces(
                textinfo="label+percent",
                textfont_size=17
            )

            fig_status.update_layout(
                height=520,
                font=dict(size=16),
                title_font=dict(size=22)
            )

            st.plotly_chart(
                fig_status,
                use_container_width=True,
                key=f"{key}_compliance_pie"
            )

    # INDIVIDUAL CATEGORY PIE CHART

    st.markdown(f"### Individual {dimension} Analysis")

    selected = st.selectbox(
        f"Select {dimension}",
        summary[dimension].tolist(),
        key=f"{key}_individual"
    )

    individual = summary[
        summary[dimension] == selected
    ].iloc[0]

    collected = individual["Notebooks Collected"]
    expected = individual["Total Strength"]

    c1, c2, c3 = st.columns(3)

    c1.metric("Expected Notebooks", f"{expected:,.0f}")
    c2.metric("Collected Notebooks", f"{collected:,.0f}")

    c3.metric(
        "Collection Rate",
        f"{individual['Collection']:.1f}%"
    )

    left, right = st.columns(2)

    with left:

        if expected > 0 and 0 <= collected <= expected:

            fig_individual = px.pie(
                names=["Collected", "Not Collected"],
                values=[collected, expected-collected],
                hole=0.40,
                title=f"{selected}: Notebook Collection",
                color_discrete_sequence=[
                    "#0D9488", "#EF4444"
                ]
            )

            fig_individual.update_traces(
                textinfo="label+percent",
                textfont_size=16
            )

            fig_individual.update_layout(height=480)

            st.plotly_chart(
                fig_individual,
                use_container_width=True,
                key=f"{key}_individual_pie"
            )

    with right:

        individual_metrics = pd.DataFrame({
            "Parameter": all_metrics,
            "Score": [
                individual[m] for m in all_metrics
            ]
        })

        fig_individual_bar = px.bar(
            individual_metrics,
            x="Parameter",
            y="Score",
            color="Parameter",
            text_auto=".1f",
            color_discrete_map=colors,
            title=f"{selected}: Performance Profile"
        )

        fig_individual_bar.add_hline(
            y=target,
            line_dash="dash",
            line_color="red"
        )

        fig_individual_bar.update_layout(
            height=480,
            font=dict(size=16),
            yaxis_ticksuffix="%",
            showlegend=False
        )

        st.plotly_chart(
            fig_individual_bar,
            use_container_width=True,
            key=f"{key}_individual_bar"
        )

    # STACKED COLLECTION GRAPH

    st.markdown("### Collected vs Not Collected")

    stacked = summary.copy()

    stacked["Not Collected"] = (
        stacked["Total Strength"] -
        stacked["Notebooks Collected"]
    )

    fig_stacked = px.bar(
        stacked,
        x=dimension,
        y=["Notebooks Collected", "Not Collected"],
        barmode="stack",
        title=f"{dimension}-wise Collection Comparison",
        color_discrete_sequence=[
            "#0D9488", "#EF4444"
        ]
    )

    fig_stacked.update_layout(
        height=550,
        font=dict(size=17),
        title_font=dict(size=24),
        legend_title_text="Collection Status"
    )

    st.plotly_chart(
        fig_stacked,
        use_container_width=True,
        key=f"{key}_stacked"
    )

# ADVANCED_PIE_BAR_ANALYSIS_END


tabs = st.tabs([
    "Executive Summary",
    "Grade Analysis",
    "Section Analysis",
    "Subject Analysis",
    "Detailed Comparison",
    "Heatmap",
    "Rankings",
    "Reports"
])

with tabs[0]:
    collected = f["Notebooks Collected"].sum()
    expected = f["Total Strength"].sum()
    rate = collected / expected * 100 if expected else float("nan")

    c = st.columns(5)

    c[0].metric("Collected", f"{collected:,}")
    c[1].metric("Collection", f"{rate:.1f}%")

    for i, metric in enumerate(metrics):
        value = f[metric].mean()
        c[i+2].metric(
            metric,
            f"{value:.1f}%",
            f"{value-target:+.1f} pp vs target"
        )

    left, right = st.columns(2)

    with left:
        if expected > 0 and 0 <= collected <= expected:
            fig = px.pie(
                names=["Collected", "Not Collected"],
                values=[collected, expected-collected],
                hole=0.65,
                title="Notebook Collection Status",
                color_discrete_sequence=["#0D9488", "#EF4444"]
            )
            st.plotly_chart(fig, use_container_width=True)

    with right:
        overall = pd.DataFrame({
            "Parameter": all_metrics,
            "Score": [f[m].mean() for m in metrics] + [rate]
        })

        fig = px.bar(
            overall,
            x="Parameter",
            y="Score",
            color="Parameter",
            text_auto=".1f",
            color_discrete_map=colors,
            title="Overall Performance"
        )

        fig.add_hline(y=target, line_dash="dash")
        fig.update_layout(yaxis_ticksuffix="%")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Dynamic Executive Findings")

    for metric in metrics:
        score = f[metric].mean()
        if pd.notna(score):
            if score < target:
                st.warning(
                    f"{metric}: {score:.1f}% — "
                    f"{target-score:.1f} percentage points below target."
                )
            else:
                st.success(
                    f"{metric}: {score:.1f}% — target achieved."
                )

with tabs[1]:
    bar_chart(f, "Grade", "Grade-wise Performance", "grade")

with tabs[2]:
    grade = st.selectbox(
        "Select Grade",
        ["All Grades"] + [g for g in grades if g in sg]
    )

    d = f if grade == "All Grades" else f[f["Grade"] == grade]

    if not d.empty:
        bar_chart(d, "Section", "Section-wise Performance", "section")

with tabs[3]:
    grade = st.selectbox(
        "Grade for Subject Analysis",
        ["All Grades"] + [g for g in grades if g in sg]
    )

    d = f if grade == "All Grades" else f[f["Grade"] == grade]

    section = st.selectbox(
        "Section for Subject Analysis",
        ["All Sections"] + sorted(d["Section"].unique())
    )

    if section != "All Sections":
        d = d[d["Section"] == section]

    if not d.empty:
        bar_chart(d, "Subject", "Subject-wise Performance", "subject")

with tabs[4]:
    dimension = st.selectbox(
        "Compare by",
        ["Grade", "Section", "Subject"]
    )

    options = f[dimension].unique().tolist()

    chosen = st.multiselect(
        "Select groups to compare",
        options,
        default=options[:2]
    )

    d = f[f[dimension].isin(chosen)]

    if not d.empty:
        bar_chart(
            d, dimension,
            "Side-by-Side Comparison",
            "comparison"
        )

    st.subheader("Grade and Section Drill-down")

    a = f.copy()
    a["Grade - Section"] = a["Grade"] + " | " + a["Section"]

    bar_chart(
        a, "Grade - Section",
        "Grade-Section Comparative Performance",
        "drilldown"
    )

with tabs[5]:
    parameter = st.selectbox(
        "Heatmap Parameter", all_metrics
    )

    a = aggregate(f, ["Grade", "Subject"])

    matrix = a.pivot(
        index="Grade",
        columns="Subject",
        values=parameter
    )

    matrix = matrix.reindex(
        sorted(matrix.index, key=grade_order)
    )

    fig = px.imshow(
        matrix,
        text_auto=".1f",
        color_continuous_scale="RdYlGn",
        zmin=0,
        zmax=100,
        aspect="auto",
        title="Grade vs Subject Performance Heatmap"
    )

    fig.update_layout(height=650)

    st.plotly_chart(fig, use_container_width=True)

with tabs[6]:
    dimension = st.selectbox(
        "Ranking Category",
        ["Grade", "Section", "Subject"]
    )

    parameter = st.selectbox(
        "Rank by",
        all_metrics + ["Overall Quality"]
    )

    a = aggregate(f, [dimension])
    a = a.dropna(subset=[parameter])
    a = a.sort_values(parameter, ascending=False)

    a["Rank"] = a[parameter].rank(
        ascending=False, method="min"
    ).astype(int)

    fig = px.bar(
        a,
        x=parameter,
        y=dimension,
        orientation="h",
        text_auto=".1f",
        color=parameter,
        color_continuous_scale="RdYlGn",
        range_color=[0,100],
        title="Performance Ranking"
    )

    fig.update_yaxes(autorange="reversed")
    fig.update_layout(height=600)

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(a.round(2), hide_index=True)

with tabs[7]:
    st.subheader("Filtered Observation Records")

    safe_columns = [
        "Grade", "Section", "Subject",
        "Notebooks Collected", "Total Strength"
    ] + metrics

    report = f[safe_columns].copy()

    st.dataframe(
        report.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download CSV Report",
        report.to_csv(index=False),
        "POMT_Filtered_Report.csv",
        "text/csv"
    )

    buffer = io.BytesIO()

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        report.to_excel(
            writer, sheet_name="Detailed Data", index=False
        )

        for dimension in ["Grade", "Section", "Subject"]:
            aggregate(f, [dimension]).to_excel(
                writer,
                sheet_name=dimension + " Summary",
                index=False
            )

        aggregate(f, ["Grade", "Section", "Subject"]).to_excel(
            writer,
            sheet_name="Detailed Comparison",
            index=False
        )

    st.download_button(
        "Download Excel Report",
        buffer.getvalue(),
        "POMT_Analysis_Report.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

st.divider()
st.caption(
    "POMT Academic Monitoring | "
    "Open Minds – A Birla School, Kankarbagh"
)



# ADDITIONAL_VISUAL_ANALYSIS

with tabs[1]:
    detailed_visual_analysis(f, "Grade", "grade_extra")

with tabs[2]:
    detailed_visual_analysis(f, "Section", "section_extra")

with tabs[3]:
    detailed_visual_analysis(f, "Subject", "subject_extra")







# BALANCED_FONT_START

st.markdown("""
<style>

/* GENERAL TEXT */
.stApp p, .stApp li {
    font-size: 17px !important;
    font-weight: 500 !important;
    line-height: 1.5 !important;
}

/* SCHOOL HEADER */
.school-name {
    font-size: 42px !important;
    font-weight: 800 !important;
}

.school-location {
    font-size: 28px !important;
    font-weight: 700 !important;
}

.dashboard-heading {
    font-size: 32px !important;
    font-weight: 800 !important;
}

.dashboard-subtitle {
    font-size: 18px !important;
    font-weight: 500 !important;
}

/* HEADINGS */
h1 {
    font-size: 34px !important;
    font-weight: 800 !important;
}

h2 {
    font-size: 28px !important;
    font-weight: 700 !important;
}

h3 {
    font-size: 23px !important;
    font-weight: 700 !important;
}

h4 {
    font-size: 20px !important;
    font-weight: 600 !important;
}

/* KPI CARDS */
[data-testid="stMetricValue"] {
    font-size: 38px !important;
    font-weight: 800 !important;
}

[data-testid="stMetricLabel"] p {
    font-size: 18px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricDelta"] {
    font-size: 16px !important;
    font-weight: 600 !important;
}

/* NAVIGATION TABS */
.stTabs [data-baseweb="tab"] {
    min-height: 44px !important;
    padding: 8px 12px !important;
}

[data-baseweb="tab"] p {
    font-size: 16px !important;
    font-weight: 600 !important;
}

/* SIDEBAR */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    font-size: 16px !important;
    font-weight: 600 !important;
}

[data-baseweb="select"] {
    font-size: 16px !important;
    font-weight: 500 !important;
}

/* GRAPH TITLES */
.js-plotly-plot .gtitle {
    font-size: 24px !important;
    font-weight: 700 !important;
}

/* AXIS LABELS AND LEGENDS */
.js-plotly-plot .xtick text,
.js-plotly-plot .ytick text,
.js-plotly-plot .legendtext {
    font-size: 16px !important;
    font-weight: 600 !important;
}

/* BAR GRAPH AND PIE CHART VALUES */
.js-plotly-plot .bartext,
.js-plotly-plot .slicetext {
    font-size: 18px !important;
    font-weight: 700 !important;
}

/* TABLES */
.stApp table th {
    font-size: 17px !important;
    font-weight: 700 !important;
}

.stApp table td {
    font-size: 16px !important;
    font-weight: 500 !important;
}

/* BUTTONS */
.stButton button,
.stDownloadButton button {
    font-size: 16px !important;
    font-weight: 600 !important;
}

</style>
""", unsafe_allow_html=True)

# BALANCED_FONT_END
