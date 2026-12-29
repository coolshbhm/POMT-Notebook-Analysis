
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


GRADE_ORDER = [
    "NUR", "K1", "K2",
    *[f"STD-{i}" for i in range(1, 13)]
]

SUBJECT_NAMES = {
    "ACCTS": "Accounts",
    "BIO": "Biology",
    "BST": "Business Studies",
    "CHE": "Chemistry",
    "ECO": "Economics",
    "ELA": "English",
    "EVS": "EVS",
    "FINE ARTS": "Fine Arts",
    "GEO": "Geography",
    "HIN": "Hindi",
    "HIS": "History",
    "ICT": "ICT",
    "MATH": "Mathematics",
    "PHY": "Physics",
    "SCI": "Science",
    "SNK": "Sanskrit",
    "SST": "Social Science"
}


PERFORMANCE_BANDS = [
    ("No Data", "#E2E8F0"),
    ("Critical", "#B91C1C"),
    ("Needs Improvement", "#C2410C"),
    ("Developing", "#7C3AED"),
    ("Good", "#1D4ED8"),
    ("Excellent", "#047857")
]


def performance_category(value):

    if pd.isna(value):
        return 0

    if value < 33:
        return 1

    if value < 50:
        return 2

    if value < 65:
        return 3

    if value < 80:
        return 4

    return 5


def premium_heatmap(
    pivot,
    title="Handwriting Performance (%)",
    key="premium_heatmap"
):

    pivot = pivot.copy()

    # Convert values to numeric percentages
    pivot = pivot.apply(
        lambda col: pd.to_numeric(
            col.astype(str).str.replace(
                "%", "", regex=False
            ),
            errors="coerce"
        )
    )

    # Identify invalid percentages
    invalid = (
        (pivot < 0) | (pivot > 100)
    )

    if invalid.to_numpy().any():
        st.warning(
            "Invalid percentages outside 0–100 "
            "have been excluded from this chart."
        )

    pivot = pivot.mask(invalid)

    # Arrange grades in academic order
    ordered_grades = [
        grade for grade in GRADE_ORDER
        if grade in pivot.index
    ]

    ordered_grades += [
        grade for grade in pivot.index
        if grade not in ordered_grades
    ]

    pivot = pivot.reindex(ordered_grades)

    # Remove completely empty rows and columns
    pivot = pivot.dropna(
        axis=0, how="all"
    ).dropna(
        axis=1, how="all"
    )

    if pivot.empty:
        st.info(
            "No data available for the selected filters."
        )
        return

    values = pivot.to_numpy(dtype=float)

    categories = np.array([
        [performance_category(v) for v in row]
        for row in values
    ])

    subjects = [
        SUBJECT_NAMES.get(str(col), str(col))
        for col in pivot.columns
    ]

    grades = pivot.index.astype(str).tolist()

    # Create a discrete colour scale
    colorscale = []

    for i, (_, color) in enumerate(
        PERFORMANCE_BANDS
    ):
        colorscale.extend([
            [i / 6, color],
            [(i + 1) / 6, color]
        ])

    # Prepare hover information
    hover_text = []

    for i, grade in enumerate(grades):

        row = []

        for j, subject in enumerate(subjects):

            value = values[i, j]
            category = categories[i, j]

            result = (
                "No data available"
                if pd.isna(value)
                else f"{value:.2f}%"
            )

            row.append(
                f"<b>{grade} | {subject}</b><br>"
                f"Performance: {result}<br>"
                f"Category: "
                f"{PERFORMANCE_BANDS[category][0]}"
            )

        hover_text.append(row)

    fig = go.Figure()

    fig.add_trace(
        go.Heatmap(
            z=categories,
            x=subjects,
            y=grades,
            zmin=-0.5,
            zmax=5.5,
            colorscale=colorscale,
            showscale=False,
            xgap=4,
            ygap=4,
            customdata=hover_text,
            hovertemplate=(
                "%{customdata}<extra></extra>"
            )
        )
    )

    # Add large, high-contrast cell labels
    for i, grade in enumerate(grades):

        for j, subject in enumerate(subjects):

            value = values[i, j]

            missing = pd.isna(value)

            fig.add_annotation(
                x=subject,
                y=grade,
                text=(
                    "—" if missing
                    else f"<b>{value:.1f}%</b>"
                ),
                showarrow=False,
                font=dict(
                    family="Arial",
                    size=13,
                    color=(
                        "#64748B"
                        if missing
                        else "#FFFFFF"
                    )
                )
            )

    # Professional chart styling
    fig.update_layout(
        title=dict(
            text=f"<b>{title}</b>",
            x=0.01,
            font=dict(
                size=26,
                color="#172554",
                family="Arial"
            )
        ),

        height=max(
            550, len(grades) * 45 + 210
        ),

        autosize=True,

        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Arial",
            size=14,
            color="#0F172A"
        ),

        margin=dict(
            l=100,
            r=25,
            t=85,
            b=180
        ),

        hoverlabel=dict(
            bgcolor="#172554",
            font_size=15,
            font_color="#FFFFFF",
            font_family="Arial"
        ),

        dragmode="zoom"
    )

    fig.update_xaxes(
        title=None,
        side="bottom",
        tickangle=-40,
        tickfont=dict(
            size=13,
            color="#172554"
        ),
        showgrid=False,
        zeroline=False,
        automargin=True
    )

    fig.update_yaxes(
        title=None,
        autorange="reversed",
        tickfont=dict(
            size=14,
            color="#172554"
        ),
        showgrid=False,
        zeroline=False,
        automargin=True
    )

    # Summary cards
    valid = values[np.isfinite(values)]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Highest Performance",
        f"{valid.max():.1f}%"
    )

    c2.metric(
        "Lowest Performance",
        f"{valid.min():.1f}%"
    )

    c3.metric(
        "Grades Covered",
        len(grades)
    )

    c4.metric(
        "Subjects Covered",
        len(subjects)
    )

    # Custom performance legend
    legend = [
        ("80–100% Excellent", "#047857"),
        ("65–<80% Good", "#1D4ED8"),
        ("50–<65% Developing", "#7C3AED"),
        ("33–<50% Improve", "#C2410C"),
        ("0–<33% Critical", "#B91C1C"),
        ("— No Data", "#64748B")
    ]

    legend_html = """
    <div style="
        display:flex;
        flex-wrap:wrap;
        gap:10px;
        padding:16px;
        background:#F8FAFC;
        border:1px solid #E2E8F0;
        border-radius:12px;
        margin:15px 0;
    ">
    """

    for label, color in legend:

        legend_html += f"""
        <span style="
            background:{color};
            color:white;
            padding:8px 13px;
            border-radius:7px;
            font-size:13px;
            font-weight:700;
        ">
            {label.replace("<", "&lt;")}
        </span>
        """

    legend_html += "</div>"

    st.markdown(
        ''.join(line.strip() for line in (''.join(line.strip() for line in (''.join(line.strip() for line in legend_html.splitlines())).splitlines())).splitlines()),
        unsafe_allow_html=True
    )

    # Display interactive heatmap
    st.plotly_chart(
        fig,
        use_container_width=True,
        key=key,
        config={
            "displaylogo": False,
            "responsive": True,
            "scrollZoom": False,
            "toImageButtonOptions": {
                "format": "png",
                "filename": key,
                "height": 1100,
                "width": 2000,
                "scale": 3
            }
        }
    )

    # Download heatmap data
    st.download_button(
        label="Download Heatmap Data (CSV)",
        data=pivot.to_csv().encode("utf-8"),
        file_name=f"{key}.csv",
        mime="text/csv",
        key=f"{key}_download"
    )

    return fig
