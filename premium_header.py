
import base64
from pathlib import Path
import streamlit as st


def render_premium_header():

    import streamlit as st
    import base64
    import mimetypes
    from pathlib import Path

    image_path = (
        Path(__file__).resolve().parent
        / 'assets/pomt-dashboard-logo.png'
    )

    image_html = ""

    if image_path.exists():

        encoded_image = base64.b64encode(
            image_path.read_bytes()
        ).decode("utf-8")

        mime_type = (
            mimetypes.guess_type(str(image_path))[0]
            or "image/jpeg"
        )

        image_html = (
            f'<img class="pomt-sapphire-banner" '
            f'src="data:{mime_type};base64,{encoded_image}" '
            f'alt="AARN Academics with Eduletics Logo">'
        )

    css = '\n<style>\n\n/* Main premium header */\n\n.pomt-sapphire-header {\n\n    display: grid;\n\n    grid-template-columns:\n        minmax(190px, 25%) minmax(0, 1fr);\n\n    border: 1px solid #CBD5E1;\n    border-radius: 20px;\n    overflow: hidden;\n\n    margin: 10px 0 30px 0;\n\n    box-shadow:\n        0 12px 35px rgba(23,52,94,0.12);\n\n    font-family: Inter, Arial, sans-serif;\n}\n\n/* Premium logo panel */\n\n.pomt-sapphire-logo-panel {\n\n    display: flex;\n\n    align-items: center;\n    justify-content: center;\n\n    padding: 28px;\n\n    background: linear-gradient(\n        145deg,\n        #FFFFFF 0%,\n        #E2E8F0 100%\n    );\n}\n\n/* Original AARN logo */\n\n.pomt-sapphire-banner {\n\n    display: block;\n\n    width: 100%;\n    max-width: 180px;\n\n    height: auto;\n    object-fit: contain;\n\n    border-radius: 16px;\n    padding: 8px;\n\n    background: #FFFFFF;\n\n    box-shadow:\n        0 6px 20px rgba(23,52,94,0.15);\n\n    margin: 0;\n}\n\n/* Sapphire content panel */\n\n.pomt-sapphire-content {\n\n    position: relative;\n\n    display: flex;\n    flex-direction: column;\n    justify-content: center;\n\n    padding: 38px 40px;\n\n    text-align: left;\n\n    background:\n\n        radial-gradient(\n            circle at 100% 0%,\n            rgba(96,165,250,0.25),\n            transparent 45%\n        ),\n\n        radial-gradient(\n            circle at 85% 100%,\n            rgba(37,99,235,0.20),\n            transparent 45%\n        ),\n\n        linear-gradient(\n            135deg,\n            #102440 0%,\n            #17345E 55%,\n            #1D4E89 100%\n        );\n\n    border-left: 4px solid #60A5FA;\n}\n\n/* School name */\n\n.pomt-sapphire-school {\n\n    font-size: 12px;\n    font-weight: 600;\n\n    letter-spacing: 1.7px;\n\n    color: #BFDBFE;\n\n    margin-bottom: 16px;\n}\n\n/* Main dashboard heading */\n\n.pomt-sapphire-title {\n\n    font-size: clamp(25px, 3vw, 46px);\n    font-weight: 800;\n\n    line-height: 1.1;\n\n    letter-spacing: 1px;\n\n    color: #FFFFFF;\n}\n\n/* Dashboard subtitle */\n\n.pomt-sapphire-subtitle {\n\n    font-size: clamp(18px, 2.3vw, 32px);\n\n    font-weight: 700;\n\n    letter-spacing: 0.8px;\n\n    color: #93C5FD;\n\n    margin-top: 8px;\n}\n\n/* Sapphire accent line */\n\n.pomt-sapphire-divider {\n\n    width: 85px;\n    height: 4px;\n\n    border-radius: 10px;\n\n    margin: 20px 0 15px 0;\n\n    background: linear-gradient(\n        90deg,\n        #60A5FA,\n        #BFDBFE\n    );\n}\n\n/* Dashboard designation */\n\n.pomt-sapphire-dashboard-label {\n\n    color: #FFFFFF;\n\n    font-size: 16px;\n    font-weight: 600;\n}\n\n/* Dashboard tagline */\n\n.pomt-sapphire-tagline {\n\n    color: #C9D9EB;\n\n    font-size: 13px;\n\n    margin-top: 8px;\n\n    line-height: 1.5;\n}\n\n/* Responsive mobile layout */\n\n@media (max-width: 768px) {\n\n    .pomt-sapphire-header {\n\n        grid-template-columns: 1fr;\n\n        border-radius: 14px;\n    }\n\n    .pomt-sapphire-logo-panel {\n\n        padding: 18px;\n    }\n\n    .pomt-sapphire-banner {\n\n        max-width: 135px;\n    }\n\n    .pomt-sapphire-content {\n\n        text-align: center;\n\n        padding: 24px 15px;\n\n        border-left: none;\n        border-top: 4px solid #60A5FA;\n    }\n\n    .pomt-sapphire-divider {\n\n        margin: 18px auto 15px auto;\n    }\n\n    .pomt-sapphire-school {\n\n        font-size: 10px;\n        letter-spacing: 1px;\n    }\n\n}\n\n</style>\n'

    html = (
        '<div class="pomt-sapphire-header">'

        '<div class="pomt-sapphire-logo-panel">'
        + image_html +
        '</div>'

        '<div class="pomt-sapphire-content">'

        '<div class="pomt-sapphire-school">'
        'OPEN MINDS – A BIRLA SCHOOL, KANKARBAGH'
        '</div>'

        '<div class="pomt-sapphire-title">'
        'POMT NOTEBOOK'
        '</div>'

        '<div class="pomt-sapphire-subtitle">'
        'OBSERVATION ANALYSIS'
        '</div>'

        '<div class="pomt-sapphire-divider"></div>'

        '<div class="pomt-sapphire-dashboard-label">'
        'Academic Intelligence Dashboard'
        '</div>'

        '<div class="pomt-sapphire-tagline">'
        'Transforming Academic Observations into Meaningful Insights'
        '</div>'

        '</div>'
        '</div>'
    )

    st.markdown(
        css.strip(),
        unsafe_allow_html=True
    )

    st.markdown(
        html.strip(),
        unsafe_allow_html=True
    )
