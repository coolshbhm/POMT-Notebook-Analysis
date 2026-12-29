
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

    css = """
    <style>

    .pomt-sapphire-header {
        background: #FFFFFF;
        border: 1px solid #D8E2ED;
        border-radius: 16px;
        overflow: hidden;
        margin-bottom: 28px;
        box-shadow: 0 6px 22px rgba(23,52,94,0.08);
    }

    
.pomt-sapphire-banner {
    display: block;
    width: min(180px, 60%);
    height: auto;
    max-height: 180px;
    object-fit: contain;
    background: transparent;
    border: none;
    margin: 24px auto 0 auto;
}


    .pomt-sapphire-content {
        padding: 18px 20px 25px;
        text-align: center;
        background: linear-gradient(
            180deg,
            #FFFFFF 0%,
            #F8FAFC 100%
        );
    }

    .pomt-sapphire-school {
        color: #64748B;
        font-family: Inter, Arial, sans-serif;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 1.8px;
        margin-bottom: 16px;
    }

    .pomt-sapphire-title {
        color: #17345E;
        font-family: Inter, Arial, sans-serif;
        font-size: clamp(24px, 3vw, 44px);
        font-weight: 800;
        line-height: 1.15;
        letter-spacing: 1px;
    }

    .pomt-sapphire-subtitle {
        color: #2563EB;
        font-family: Inter, Arial, sans-serif;
        font-size: clamp(18px, 2.2vw, 30px);
        font-weight: 700;
        letter-spacing: 1px;
        margin-top: 8px;
    }

    .pomt-sapphire-divider {
        width: 65px;
        height: 4px;
        border-radius: 10px;
        background: #2563EB;
        margin: 20px auto;
    }

    .pomt-sapphire-dashboard-label {
        color: #17345E;
        font-size: 15px;
        font-weight: 600;
        font-family: Inter, Arial, sans-serif;
    }

    .pomt-sapphire-tagline {
        color: #64748B;
        font-family: Inter, Arial, sans-serif;
        font-size: 13px;
        font-weight: 400;
        margin-top: 8px;
    }

    @media (max-width: 768px) {

        .pomt-sapphire-banner {
            max-height: 210px;
        }

        .pomt-sapphire-content {
            padding: 22px 12px;
        }

        .pomt-sapphire-school {
            font-size: 10px;
            letter-spacing: 1px;
        }
    }

    </style>
    """

    html = (
        '<div class="pomt-sapphire-header">'
        + image_html +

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

        '</div></div>'
    )

    st.markdown(
        css.strip(),
        unsafe_allow_html=True
    )

    st.markdown(
        html.strip(),
        unsafe_allow_html=True
    )
