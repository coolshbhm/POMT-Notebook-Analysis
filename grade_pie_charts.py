
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import re


def render_grade_pie_charts(result):

    # Performance parameters and colours
    parameters = [
        "Handwriting",
        "Presentation Quality",
        "Split-Up Compliance",
        "Collection"
    ]

    colours = [
        "#2563EB",
        "#0F766E",
        "#D97706",
        "#7C3AED"
    ]

    required = ["Grade", "Overall Quality"] + parameters

    missing = [
        column for column in required
        if column not in result.columns
    ]

    if missing:
        st.warning(
            "Pie charts unavailable. Missing columns: "
            + ", ".join(missing)
        )
        return

    data = result[required].copy()

    if data.empty:
        st.info("No grade data available.")
        return

    for parameter in parameters:
        data[parameter] = pd.to_numeric(
            data[parameter],
            errors="coerce"
        )

    # Natural grade ordering
    def grade_order(grade):

        grade = str(grade).upper()

        if grade in ["NUR", "NURSERY", "PRE-NURSERY"]:
            return -3

        if grade in ["K1", "LKG", "KG-1"]:
            return -2

        if grade in ["K2", "UKG", "KG-2"]:
            return -1

        numbers = re.findall(r"\d+", grade)

        return int(numbers[0]) if numbers else 999

    data["_order"] = data["Grade"].apply(grade_order)

    data = data.sort_values("_order")

    st.divider()

    st.subheader("Grade-wise Performance Pie Charts")

    st.caption(
        "Individual grade analysis across all four "
        "academic performance parameters."
    )

    # Grade selection
    available_grades = data["Grade"].tolist()

    selected_grade = st.selectbox(
        "Select Grade for Pie Chart Analysis",
        ["All Grades"] + available_grades,
        key="grade_pie_chart_selector"
    )

    if selected_grade != "All Grades":

        data = data[
            data["Grade"] == selected_grade
        ]


    selected_parameter = st.selectbox(
        "Select Performance Parameter",
        ["Overall Quality"] + parameters,
        key="grade_pie_parameter_selector"
    )

    selected_colour = (
        "#492675"
        if selected_parameter == "Overall Quality"
        else colours[parameters.index(selected_parameter)]
    )


    st.caption(
        f"{selected_parameter}: Achievement vs Remaining"
    )

    # Three charts per row
    records = data.to_dict("records")

    for start in range(0, len(records), 3):

        columns = st.columns(3)

        for col, row in zip(
            columns,
            records[start:start + 3]
        ):

            grade = str(row["Grade"])

            value = float(row[selected_parameter])
            values = [value, 100 - value]

            with col:

                if any(
                    pd.isna(v) or v < 0 or v > 100
                    for v in values
                ):
                    st.warning(
                        f"{grade}: Missing or invalid "
                        "performance percentages."
                    )
                    continue


                average = value

                fig = go.Figure(
                    data=[
                        go.Pie(
                            labels=[selected_parameter, "Remaining"],
                            values=values,
                            hole=0.64,
                            sort=False,
                            direction="clockwise",
                            rotation=0,
                            marker=dict(
                                colors=[selected_colour, "#DC2626"],
                                line=dict(
                                    color="#FFFFFF",
                                    width=3
                                )
                            ),
                            text=["", f"{values[1]:.1f}%"],
                            textinfo="text",
                            textposition="inside",
                            insidetextfont=dict(
                                size=14,
                                color="white"
                            ),
                            hovertemplate=(
                                "<b>%{label}</b><br>"
                                "Performance: %{value:.2f}%<br>"
                                "Percentage: "
                                "%{percent}<extra></extra>"
                            )
                        )
                    ]
                )


                centre_label = {
                    "Overall Quality": "Overall Quality",
                    "Handwriting": "Handwriting",
                    "Presentation Quality":
                        "Presentation<br>Quality",
                    "Split-Up Compliance":
                        "Split-Up<br>Compliance",
                    "Collection": "Collection"
                }.get(
                    selected_parameter,
                    selected_parameter
                )

                fig.update_layout(

                    title=dict(
                        text=f"<b>{grade}</b>",
                        x=0.5,
                        xanchor="center",
                        font=dict(
                            size=22,
                            color="#492675"
                        )
                    ),

                    annotations=[
                        dict(
                            text=(
                                f"<b>{average:.1f}%</b>"
                                f'<br><span style="font-size:13px;">{centre_label}</span>'
                            ),
                            x=0.5,
                            y=0.5,
                            font=dict(
                                size=19,
                                color="#492675"
                            ),
                            showarrow=False
                        )
                    ],

                    showlegend=False,

                    height=320,

                    margin=dict(
                        t=60,
                        b=15,
                        l=15,
                        r=15
                    ),

                    paper_bgcolor="#F8F3FC",
                    plot_bgcolor="#F8F3FC",

                    font=dict(
                        family="Arial",
                        color="#492675"
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    key=f"grade_donut_{grade}",
                    config={
                        "displaylogo": False,
                        "responsive": True
                    }
                )

                # Actual parameter percentages
                for parameter, value, colour in zip(
                    [selected_parameter, "Remaining"],
                    values,
                    [selected_colour, "#DC2626"]
                ):

                    st.markdown(
                        f'<div style="display:flex;'
                        f'justify-content:space-between;'
                        f'padding:5px 8px;'
                        f'font-size:13px;">'
                        f'<span style="color:{colour};">'
                        f'● {parameter}</span>'
                        f'<b>{value:.2f}%</b>'
                        f'</div>',
                        unsafe_allow_html=True
                    )


    st.caption(
        "Each chart represents the selected "
        "parameter out of 100%."
    )

    st.divider()
