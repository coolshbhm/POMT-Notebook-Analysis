
import streamlit as st
import html


def render_premium_rankings(result, category, parameter):

    if result.empty:
        st.info("No ranking data available.")
        return

    ranked = result.sort_values(
        "Rank", ascending=True
    )

    highest = ranked.iloc[0]
    lowest = ranked.iloc[-1]

    gap = float(
        highest[parameter] - lowest[parameter]
    )

    # Premium KPI cards
    cards = [
        (
            "🏆 Highest Performer",
            highest[category],
            f"{highest[parameter]:.2f}%",
            "#166534",
            "#F0FDF4"
        ),
        (
            "📉 Lowest Performer",
            lowest[category],
            f"{lowest[parameter]:.2f}%",
            "#991B1B",
            "#FFF1F2"
        ),
        (
            "📊 Performance Gap",
            "Percentage points",
            f"{gap:.2f}",
            "#92400E",
            "#FFFBEB"
        )
    ]

    columns = st.columns(3)

    for col, card in zip(columns, cards):

        label, name, value, colour, bg = card

        with col:

            st.html(f"""
<div style="
    background:{bg};
    border:1px solid {colour};
    border-left:6px solid {colour};
    border-radius:15px;
    padding:20px;
    min-height:150px;
    box-shadow:0 4px 12px rgba(0,0,0,0.08);
">
    <div style="font-size:15px;color:{colour};
        font-weight:700;">
        {label}
    </div>
    <div style="font-size:34px;color:{colour};
        font-weight:800;margin:10px 0;">
        {value}
    </div>
    <div style="font-size:16px;color:{colour};
        font-weight:600;">
        {html.escape(str(name))}
    </div>
</div>
""")

    st.write("")

    def ranking_table(data, top=True):

        if top:
            title = "🏆 Top 5 Performers"
            dark = "#166534"
            light = "#F0FDF4"
            border = "#BBF7D0"
            bar = "#16A34A"
            gradient = "#15803D"
        else:
            title = "📉 Bottom 5 Performers"
            dark = "#991B1B"
            light = "#FFF1F2"
            border = "#FECACA"
            bar = "#DC2626"
            gradient = "#B91C1C"

        rows = ""

        medals = {
            1: "🥇",
            2: "🥈",
            3: "🥉"
        }

        for _, row in data.iterrows():

            rank = int(row["Rank"])
            name = html.escape(str(row[category]))
            score = float(row[parameter])

            width = max(0, min(score, 100))

            medal = medals.get(rank, "") if top else ""

            rows += f"""
<tr style="border-bottom:1px solid {border};">
    <td style="
        padding:16px 10px;
        font-size:17px;
        font-weight:800;
        color:{dark};
        text-align:center;">
        {medal} {rank}
    </td>

    <td style="
        padding:16px 10px;
        font-size:16px;
        font-weight:700;
        color:#1E293B;">
        {name}
    </td>

    <td style="padding:12px 15px;min-width:110px;">

        <div style="
            text-align:right;
            font-size:18px;
            font-weight:800;
            color:{dark};">
            {score:.2f}%
        </div>

        <div style="
            background:{border};
            height:8px;
            border-radius:10px;
            margin-top:7px;
            overflow:hidden;">

            <div style="
                width:{width}%;
                height:8px;
                background:{bar};
                border-radius:10px;">
            </div>

        </div>

    </td>
</tr>
"""

        return f"""
<div style="
    border:1px solid {border};
    border-radius:16px;
    overflow:hidden;
    background:{light};
    box-shadow:0 5px 15px rgba(0,0,0,0.08);">

    <div style="
        background:linear-gradient(
            135deg,{dark},{gradient}
        );
        padding:20px;
        color:white;
        font-size:23px;
        font-weight:800;">
        {title}
    </div>

    <div style="overflow-x:auto;">

        <table style="
            width:100%;
            border-collapse:collapse;
            background:{light};">

            <thead>
                <tr style="
                    background:{border};
                    color:{dark};">

                    <th style="padding:14px;">
                        Rank
                    </th>

                    <th style="padding:14px;">
                        {html.escape(str(category))}
                    </th>

                    <th style="padding:14px;">
                        {html.escape(str(parameter))}
                    </th>

                </tr>
            </thead>

            <tbody>
                {rows}
            </tbody>

        </table>

    </div>

</div>
"""

    left, right = st.columns(2)

    with left:
        st.html(
            ranking_table(
                ranked.head(5),
                top=True
            )
        )

    with right:
        st.html(
            ranking_table(
                ranked.tail(5),
                top=False
            )
        )

    if len(ranked) < 10:
        st.caption(
            "Top and bottom groups may overlap "
            "when fewer than 10 records are available."
        )

    st.write("")
