
import base64
from pathlib import Path
import streamlit as st


def render_premium_header():

    image_path = Path(__file__).resolve().parent / "omk-building-og.jpg"

    image_base64 = base64.b64encode(
        image_path.read_bytes()
    ).decode("utf-8")

    header_html = """
<style>

/* =========================================
   ROYAL PURPLE AND ROSE GOLD HEADER
   ========================================= */

.omk-premium {
    width: 100%;
    margin: 0 auto 28px auto;
    padding: 0;
    overflow: hidden;
    border-radius: 20px;
    border: 1px solid #B77B65;
    box-shadow: 0 12px 35px rgba(73,38,117,0.18);
    font-family: Arial, sans-serif;
    box-sizing: border-box;
}

/* SCHOOL IDENTITY */

.omk-premium .school-identity {
    text-align: center;
    padding: 30px 15px;
    background: linear-gradient(
        120deg,
        #CBB6E8,
        #DED2F1,
        #F1D5E2,
        #D7BFE9
    );
    background-size: 300% 300%;
    animation: omkGradient 12s ease infinite;
}

.omk-premium .school-symbol {
    font-size: 42px;
    margin-bottom: 10px;
    animation: omkFadeUp 0.8s ease both;
}

.omk-premium .school-name {
    color: #492675;
    font-size: clamp(23px, 3.5vw, 42px);
    font-weight: 900;
    letter-spacing: 1.5px;
    line-height: 1.25;
    margin: 5px 0 12px;
    animation: omkFadeUp 1s ease both;
}

.omk-premium .school-location {
    color: #963C68;
    font-size: clamp(12px, 1.5vw, 17px);
    font-weight: 700;
    letter-spacing: 4px;
    animation: omkFadeUp 1.2s ease both;
}

/* DECORATIVE ROSE GOLD DIVIDER */

.omk-premium .ornament {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 12px;
    margin: 18px auto 0;
    color: #B77B65;
}

.omk-premium .ornament-line {
    width: 85px;
    height: 2px;
    background: linear-gradient(
        90deg,
        transparent,
        #B77B65,
        transparent
    );
}

.omk-premium .rose-divider {
    height: 4px;
    width: 100%;
    background: linear-gradient(
        90deg,
        #9F6552,
        #E5B9A6,
        #B77B65,
        #E5B9A6,
        #9F6552
    );
}

/* SCHOOL PHOTOGRAPH */

.omk-premium .photo-container {
    width: 100%;
    height: 300px;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #492675;
    line-height: 0;
}

.omk-premium .school-photo {
    width: 100%;
    height: 300px;
    display: block;
    margin: 0;
    padding: 0;
    border: none;
    object-fit: cover;
    object-position: center 50%;
    transition: transform 0.8s ease;
}

.omk-premium .photo-container:hover .school-photo {
    transform: scale(1.035);
}

/* DASHBOARD TITLE SECTION */

.omk-premium .dashboard-heading {
    text-align: center;
    padding: 35px 20px 30px;
    background: linear-gradient(
        135deg,
        #DED2F1,
        #F1D5E2,
        #D8C5ED,
        #F4DCE7
    );
    background-size: 300% 300%;
    animation: omkGradient 15s ease infinite;
}

.omk-premium .eyebrow {
    color: #754264;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 4px;
    margin-bottom: 18px;
    animation: omkFadeUp 0.8s ease both;
}

.omk-premium .main-title {
    color: #492675;
    font-size: clamp(30px, 4.5vw, 52px);
    font-weight: 900;
    letter-spacing: 2px;
    line-height: 1.2;
    animation: omkFadeUp 1s ease both;
}

.omk-premium .sub-title {
    color: #963C68;
    font-size: clamp(23px, 3.5vw, 38px);
    font-weight: 800;
    letter-spacing: 1.5px;
    margin-top: 8px;
    animation: omkFadeUp 1.2s ease both;
}

.omk-premium .title-divider {
    width: 140px;
    height: 4px;
    margin: 22px auto;
    border-radius: 10px;
    background: linear-gradient(
        90deg,
        transparent,
        #B77B65,
        #DDAA95,
        #B77B65,
        transparent
    );
}

.omk-premium .tagline {
    color: #65466F;
    font-size: 15px;
    font-weight: 500;
    line-height: 1.5;
    animation: omkFadeUp 1.4s ease both;
}

/* PREMIUM FEATURE CARDS */

.omk-premium .feature-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 16px;
    max-width: 950px;
    margin: 30px auto 5px;
}

.omk-premium .feature-card {
    padding: 20px 8px;
    border-radius: 15px;
    color: #FFFFFF;
    text-align: center;
    border: 1px solid rgba(255,255,255,0.35);
    box-shadow: 0 7px 16px rgba(73,38,117,0.18);
    transition: transform 0.35s ease,
                box-shadow 0.35s ease,
                filter 0.35s ease;
}

.omk-premium .feature-card:hover {
    transform: translateY(-7px);
    box-shadow: 0 15px 25px rgba(73,38,117,0.28);
    filter: brightness(1.08);
}

.omk-premium .observe {
    background: linear-gradient(145deg,#8260C3,#6543A0);
}

.omk-premium .analyse {
    background: linear-gradient(145deg,#BD638F,#963C68);
}

.omk-premium .improve {
    background: linear-gradient(145deg,#607BC0,#435B9B);
}

.omk-premium .excel {
    background: linear-gradient(145deg,#B77B65,#925B39);
}

.omk-premium .feature-icon {
    font-size: 30px;
    margin-bottom: 9px;
}

.omk-premium .feature-title {
    font-size: 15px;
    font-weight: 700;
    letter-spacing: 0.5px;
}

/* ANIMATION EFFECTS */

@keyframes omkGradient {
    0%, 100% {
        background-position: 0% 50%;
    }
    50% {
        background-position: 100% 50%;
    }
}

@keyframes omkFadeUp {
    from {
        opacity: 0;
        transform: translateY(16px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* MOBILE RESPONSIVENESS */

@media (max-width: 600px) {

    .omk-premium .feature-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
    }

    .omk-premium .school-location {
        letter-spacing: 2px;
    }

    .omk-premium .eyebrow {
        letter-spacing: 2px;
    }

    .omk-premium .dashboard-heading {
        padding: 25px 12px;
    }
}

/* ACCESSIBILITY */

@media (prefers-reduced-motion: reduce) {

    .omk-premium,
    .omk-premium * {
        animation: none !important;
        transition: none !important;
    }
}

</style>

<div class="omk-premium">

<div class="school-identity">
    <div class="school-symbol">🎓</div>
    <div class="school-name">
        OPEN MINDS A BIRLA SCHOOL
    </div>
    <div class="school-location">
        KANKARBAGH · PATNA
    </div>
    <div class="ornament">
        <span class="ornament-line"></span>
        ◆
        <span class="ornament-line"></span>
    </div>
</div>

<div class="rose-divider"></div>

<div class="photo-container">
    <img
        class="school-photo"
        src="data:image/jpeg;base64,__SCHOOL_IMAGE__"
        alt="Open Minds A Birla School, Kankarbagh, Patna"
    >
</div>

<div class="rose-divider"></div>

<div class="dashboard-heading">

    <div class="eyebrow">
        ACADEMIC INTELLIGENCE DASHBOARD
    </div>

    <div class="main-title">
        POMT NOTEBOOK
    </div>

    <div class="sub-title">
        OBSERVATION ANALYSIS
    </div>

    <div class="title-divider"></div>

    <div class="tagline">
        Transforming Academic Observations into Meaningful Insights
    </div>

    <div class="feature-grid">

        <div class="feature-card observe">
            <div class="feature-icon">📚</div>
            <div class="feature-title">Observe</div>
        </div>

        <div class="feature-card analyse">
            <div class="feature-icon">📊</div>
            <div class="feature-title">Analyse</div>
        </div>

        <div class="feature-card improve">
            <div class="feature-icon">🎯</div>
            <div class="feature-title">Improve</div>
        </div>

        <div class="feature-card excel">
            <div class="feature-icon">🏆</div>
            <div class="feature-title">Excel</div>
        </div>

    </div>

</div>

<div class="rose-divider"></div>

</div>
"""

    header_html = header_html.replace(
        "__SCHOOL_IMAGE__",
        image_base64
    )

    st.markdown(
        header_html,
        unsafe_allow_html=True
    )
