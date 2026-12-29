
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import re


def render_grade_pie_charts(
    result,
    category="Grade",
    context="analysis",
    show_group_selector=True
):

    parameters = {
        "Overall Quality": "#492675",
        "Handwriting": "#2563EB",
        "Presentation Quality": "#0F766E",
        "Split-Up Compliance": "#D97706",
        "Collection": "#7C3AED"
    }

    remaining_colour = "#DC2626"

    required = [category] + list(parameters)

    missing = [
        column for column in required
        if column not in result.columns
    ]

    if missing:

        st.warning(
            "Chart data unavailable: "
            + ", ".join(missing)
        )
        return

    data = result[required].copy()

    if data.empty:

        st.info("No data available for analysis.")
        return

    # Convert percentages to numeric values
    for parameter in parameters:

        data[parameter] = pd.to_numeric(
            data[parameter],
            errors="coerce"
        )

    # Correct natural grade ordering
    def grade_order(grade):

        grade = str(grade).strip().upper()

        if grade in [
            "NUR", "NURSERY", "PRE-NURSERY"
        ]:
            return -3

        if grade in ["K1", "LKG", "KG-1"]:
            return -2

        if grade in ["K2", "UKG", "KG-2"]:
            return -1

        numbers = re.findall(r"\d+", grade)

        return int(numbers[0]) if numbers else 999

    if category == "Grade":

        data["_order"] = data[category].apply(
            grade_order
        )

        data = data.sort_values("_order")

    else:

        data = data.sort_values(category)

    # Unique widget keys for every analysis page
    prefix = f"donut_{context}_{category}"

    st.divider()

    if context == "comparison":

        st.subheader(
            f"Comparative {category}-wise Pie Charts"
        )

    else:

        st.subheader(
            f"{category}-wise Performance Pie Charts"
        )

    # Group selection for individual analysis pages
    if show_group_selector:

        filter1, filter2 = st.columns(2)

        available_groups = (
            data[category].drop_duplicates().tolist()
        )

        with filter1:

            selected_group = st.selectbox(
                f"Select {category} for Pie Chart Analysis",
                ["All"] + available_groups,
                key=f"{prefix}_group"
            )

        with filter2:

            selected_parameter = st.selectbox(
                "Select Performance Parameter",
                list(parameters.keys()),
                key=f"{prefix}_parameter"
            )

        if selected_group != "All":

            data = data[
                data[category] == selected_group
            ]

    else:

        # Detailed Comparison already has group selection
        selected_parameter = st.selectbox(
            "Select Performance Parameter",
            list(parameters.keys()),
            key=f"{prefix}_parameter"
        )

    selected_colour = parameters[
        selected_parameter
    ]

    # Properly formatted centre labels
    centre_label = {
        "Overall Quality": "Overall Quality",
        "Handwriting": "Handwriting",
        "Presentation Quality":
            "Presentation<br>Quality",
        "Split-Up Compliance":
            "Split-Up<br>Compliance",
        "Collection": "Collection"
    }[selected_parameter]

    # Dynamic colour legend
    st.markdown(
        f"""
        <div style="
            display:flex;
            flex-wrap:wrap;
            justify-content:center;
            gap:30px;
            padding:15px;
            background:#F3EAF8;
            border-radius:12px;
            font-weight:600;
        ">
            <span style="color:{selected_colour};">
                ● {selected_parameter}
            </span>
            <span style="color:#DC2626;">
                ● Remaining Percentage
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Three charts per row
    records = data.to_dict("records")

    for start in range(0, len(records), 3):

        columns = st.columns(3)

        for index, (col, row) in enumerate(
            zip(columns, records[start:start+3])
        ):

            group = str(row[category])

            value = row[selected_parameter]

            with col:

                if (
                    pd.isna(value)
                    or value < 0
                    or value > 100
                ):

                    st.warning(
                        f"{group}: Performance data "
                        "unavailable or invalid."
                    )

                    continue

                achieved = float(value)

                remaining = 100.0 - achieved

                # Interactive doughnut chart
                fig = go.Figure(
                    data=[
                        go.Pie(

                            labels=[
                                selected_parameter,
                                "Remaining"
                            ],

                            values=[
                                achieved,
                                remaining
                            ],

                            hole=0.64,
                            sort=False,
                            rotation=0,
                            direction="clockwise",

                            marker=dict(
                                colors=[
                                    selected_colour,
                                    remaining_colour
                                ],

                                line=dict(
                                    color="#FFFFFF",
                                    width=3
                                )
                            ),

                            # Percentage only on red slice
                            text=[
                                "",
                                f"{remaining:.1f}%"
                                if remaining > 0 else ""
                            ],

                            textinfo="text",
                            textposition="inside",

                            insidetextfont=dict(
                                size=14,
                                color="#FFFFFF"
                            ),

                            hovertemplate=(
                                "<b>%{label}</b><br>"
                                "Percentage: %{value:.2f}%"
                                "<extra></extra>"
                            )
                        )
                    ]
                )

                # Premium chart styling
                fig.update_layout(

                    title=dict(
                        text=f"<b>{group}</b>",
                        x=0.5,
                        xanchor="center",
                        font=dict(
                            size=21,
                            color="#492675"
                        )
                    ),

                    annotations=[
                        dict(
                            text=(
                                f"<b>{achieved:.1f}%</b>"
                                f"<br><span style="
                                f"'font-size:13px;'>"
                                f"{centre_label}</span>"
                            ),

                            x=0.5,
                            y=0.5,
                            align="center",
                            showarrow=False,

                            font=dict(
                                size=19,
                                color="#492675"
                            )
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

                    key=(
                        f"{prefix}_chart_"
                        f"{start + index}"
                    ),

                    config={
                        "displaylogo": False,
                        "responsive": True
                    }
                )

                # Display actual percentages below charts
                st.markdown(
                    f"""
                    <div style="
                        display:flex;
                        justify-content:space-between;
                        padding:6px 8px;
                        font-size:13px;
                    ">
                        <span style="
                            color:{selected_colour};
                        ">
                            ● {selected_parameter}
                        </span>

                        <b>{achieved:.2f}%</b>
                    </div>

                    <div style="
                        display:flex;
                        justify-content:space-between;
                        padding:6px 8px;
                        font-size:13px;
                        color:#DC2626;
                    ">
                        <span>● Remaining</span>

                        <b>{remaining:.2f}%</b>
                    </div>
                    """,

                    unsafe_allow_html=True
                )

    st.caption(
        f"Each chart represents "
        f"{selected_parameter} out of 100%."
    )

    st.divider()
