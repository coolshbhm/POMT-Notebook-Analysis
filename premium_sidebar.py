
import streamlit as st


def apply_premium_sidebar():

    st.html("""
<style>

/* =========================================
   POMT MIDNIGHT BLUE & EMERALD SIDEBAR
   ========================================= */

section[data-testid="stSidebar"] {

    --sidebar-dark: #071E2D;
    --sidebar-panel: #123C4A;
    --sidebar-teal: #087F8C;
    --sidebar-emerald: #34D399;
    --sidebar-mint: #99F6E4;
    --sidebar-white: #FFFFFF;

    background: linear-gradient(
        160deg,
        #071E2D 0%,
        #0B2A3C 45%,
        #123C4A 100%
    ) !important;

    border-right: 2px solid #34D399;

    box-shadow: 5px 0 20px
        rgba(7, 30, 45, 0.15);
}


/* SIDEBAR SPACING */

section[data-testid="stSidebar"]
[data-testid="stSidebarUserContent"] {

    padding-top: 1.5rem;
    padding-bottom: 2rem;
}


/* TEXT AND LABELS */

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] h4 {

    color: #F0FDFA !important;
}


/* MAIN HEADINGS */

section[data-testid="stSidebar"] h1 {

    font-size: 30px !important;
    font-weight: 850 !important;
    letter-spacing: -0.8px;

    padding-bottom: 12px;

    border-bottom: 3px solid #34D399;

    text-shadow: 0 2px 8px
        rgba(52, 211, 153, 0.20);
}


section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {

    font-weight: 750 !important;

    color: #99F6E4 !important;

    padding: 10px 12px;

    border-left: 4px solid #34D399;

    background: rgba(18, 60, 74, 0.65);

    border-radius: 7px;
}


/* CAPTIONS */

section[data-testid="stSidebar"]
[data-testid="stCaptionContainer"] p {

    color: #99F6E4 !important;

    font-size: 12px !important;
}


/* RADIO GROUPS */

section[data-testid="stSidebar"]
[data-testid="stRadio"] div[role="radiogroup"] {

    gap: 5px;
}


section[data-testid="stSidebar"]
[data-testid="stRadio"] label[data-baseweb="radio"] {

    background: rgba(18, 60, 74, 0.35);

    border: 1px solid transparent;

    border-radius: 9px;

    padding: 10px 12px;

    margin: 2px 0;

    transition: background 0.2s ease,
                border-color 0.2s ease,
                transform 0.2s ease;
}


section[data-testid="stSidebar"]
[data-testid="stRadio"] label[data-baseweb="radio"]:hover {

    background: #123C4A;

    border-color: #34D399;

    transform: translateX(3px);
}


/* SELECTED RADIO OPTION */

section[data-testid="stSidebar"]
[data-testid="stRadio"]
label[data-baseweb="radio"]:has(input:checked) {

    background: linear-gradient(
        110deg,
        #087F8C,
        #0F766E
    ) !important;

    border: 1px solid #34D399;

    border-left: 4px solid #34D399;

    box-shadow: 0 3px 12px
        rgba(52, 211, 153, 0.12);
}


section[data-testid="stSidebar"]
[data-testid="stRadio"]
label[data-baseweb="radio"]:has(input:checked) p {

    color: #FFFFFF !important;

    font-weight: 700 !important;
}


/* BUTTONS */

section[data-testid="stSidebar"]
[data-testid="stButton"] button,

section[data-testid="stSidebar"]
[data-testid="stDownloadButton"] button,

section[data-testid="stSidebar"]
[data-testid="stFormSubmitButton"] button {

    background: linear-gradient(
        135deg,
        #087F8C,
        #0F766E
    ) !important;

    color: #FFFFFF !important;

    border: 1px solid #34D399 !important;

    border-radius: 10px !important;

    min-height: 42px;

    font-weight: 650 !important;

    transition: all 0.2s ease;
}


section[data-testid="stSidebar"]
[data-testid="stButton"] button:hover,

section[data-testid="stSidebar"]
[data-testid="stDownloadButton"] button:hover,

section[data-testid="stSidebar"]
[data-testid="stFormSubmitButton"] button:hover {

    background: #34D399 !important;

    color: #071E2D !important;

    box-shadow: 0 3px 15px
        rgba(52, 211, 153, 0.25);
}


section[data-testid="stSidebar"]
button:hover p {

    color: inherit !important;
}


/* SELECTBOX AND MULTISELECT */

section[data-testid="stSidebar"]
[data-baseweb="select"] > div {

    background: #123C4A !important;

    color: #FFFFFF !important;

    border: 1px solid #287E82 !important;

    border-radius: 10px !important;

    min-height: 44px;

    transition: border-color 0.2s ease,
                box-shadow 0.2s ease;
}


section[data-testid="stSidebar"]
[data-baseweb="select"] > div:hover {

    border-color: #34D399 !important;

    box-shadow: 0 0 8px
        rgba(52, 211, 153, 0.15);
}


section[data-testid="stSidebar"]
[data-baseweb="select"] span,

section[data-testid="stSidebar"]
[data-baseweb="select"] input {

    color: #FFFFFF !important;
}


section[data-testid="stSidebar"]
[data-baseweb="select"] svg {

    fill: #99F6E4 !important;
}


section[data-testid="stSidebar"]
[data-baseweb="tag"] {

    background: #087F8C !important;

    border-radius: 6px !important;

    color: #FFFFFF !important;
}


/* AUTHENTICATION INPUTS */

section[data-testid="stSidebar"]
[data-baseweb="input"] {

    background: #123C4A !important;

    border: 1px solid #287E82 !important;

    border-radius: 9px !important;
}


section[data-testid="stSidebar"]
[data-baseweb="input"] input {

    color: #FFFFFF !important;

    background: transparent !important;

    caret-color: #34D399;
}


section[data-testid="stSidebar"]
[data-baseweb="input"] input::placeholder {

    color: #A7D8D5 !important;
}


section[data-testid="stSidebar"]
[data-baseweb="input"] button {

    color: #99F6E4 !important;
}


/* FILE UPLOAD PANEL */

section[data-testid="stSidebar"]
[data-testid="stFileUploaderDropzone"] {

    background: linear-gradient(
        145deg,
        #123C4A,
        #0B2A3C
    ) !important;

    border: 1.5px dashed #34D399 !important;

    border-radius: 14px !important;

    padding: 16px !important;
}


section[data-testid="stSidebar"]
[data-testid="stFileUploaderDropzone"] small {

    color: #99F6E4 !important;
}


section[data-testid="stSidebar"]
[data-testid="stFileUploaderDropzone"] button {

    background: #087F8C !important;

    color: #FFFFFF !important;

    border: 1px solid #34D399 !important;

    border-radius: 8px !important;
}


section[data-testid="stSidebar"]
[data-testid="stFileUploaderDropzone"] svg {

    color: #34D399 !important;
}


/* PERFORMANCE BENCHMARK SLIDER */

section[data-testid="stSidebar"]
[data-testid="stSlider"] {

    background: rgba(18, 60, 74, 0.85);

    border: 1px solid #287E82;

    border-radius: 12px;

    padding: 14px;
}


section[data-testid="stSidebar"]
[data-baseweb="slider"] [role="slider"] {

    background-color: #34D399 !important;

    border: 2px solid #99F6E4 !important;

    box-shadow: 0 0 10px
        rgba(52, 211, 153, 0.45);
}


section[data-testid="stSidebar"]
[data-testid="stSliderThumbValue"] {

    color: #34D399 !important;

    font-size: 18px !important;

    font-weight: 800 !important;
}


/* DIVIDERS */

section[data-testid="stSidebar"] hr {

    border: none !important;

    height: 2px;

    background: linear-gradient(
        90deg,
        transparent,
        #34D399,
        transparent
    );

    margin: 22px 0 !important;
}


/* SCROLLBAR */

section[data-testid="stSidebar"] * {

    scrollbar-width: thin;

    scrollbar-color: #087F8C #071E2D;
}


section[data-testid="stSidebar"]
::-webkit-scrollbar {

    width: 6px;
}


section[data-testid="stSidebar"]
::-webkit-scrollbar-track {

    background: #071E2D;
}


section[data-testid="stSidebar"]
::-webkit-scrollbar-thumb {

    background: #087F8C;

    border-radius: 10px;
}


/* SIDEBAR COLLAPSE BUTTON */

section[data-testid="stSidebar"]
[data-testid="stSidebarCollapseButton"] button {

    color: #99F6E4 !important;
}


/* KEYBOARD ACCESSIBILITY */

section[data-testid="stSidebar"]
button:focus-visible,

section[data-testid="stSidebar"]
input:focus-visible {

    outline: 2px solid #34D399 !important;

    outline-offset: 3px;
}


/* REDUCED MOTION */

@media (prefers-reduced-motion: reduce) {

    section[data-testid="stSidebar"] * {

        transition: none !important;

        animation: none !important;

        transform: none !important;
    }
}

</style>
""")


def render_sidebar_footer():

    with st.sidebar:

        st.html("""
<div style="
    background:linear-gradient(
        145deg,#123C4A,#071E2D
    );
    border:1px solid #087F8C;
    border-top:3px solid #34D399;
    border-radius:14px;
    padding:20px 12px;
    margin-top:25px;
    text-align:center;
    box-shadow:0 4px 15px
        rgba(0,0,0,0.15);
">

    <div style="
        font-size:30px;
        margin-bottom:8px;">
        🏫
    </div>

    <div style="
        color:#34D399;
        font-size:14px;
        font-weight:800;
        line-height:1.6;">
        OPEN MINDS – A BIRLA SCHOOL
    </div>

    <div style="
        color:#FFFFFF;
        font-size:13px;
        margin-top:4px;">
        Kankarbagh, Patna
    </div>

    <div style="
        height:1px;
        background:#087F8C;
        margin:14px 0;">
    </div>

    <div style="
        color:#99F6E4;
        font-size:11px;
        line-height:1.8;">
        Observe • Analyse • Improve • Excel
    </div>

    <div style="
        color:#99F6E4;
        font-size:10px;
        margin-top:10px;">
        POMT Academic Intelligence Dashboard
    </div>

</div>
""")


# PLATINUM SAPPHIRE SIDEBAR

_apply_original_premium_sidebar = apply_premium_sidebar

def apply_premium_sidebar():

    import streamlit as st

    # Preserve existing sidebar functionality
    _apply_original_premium_sidebar()

    st.markdown("""
    <style>

    section[data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #183457,
            #102747
        ) !important;

        border-right: 1px solid #D8E2ED !important;
    }

    section[data-testid="stSidebar"]
    [data-testid="stSidebarContent"] {
        background: transparent !important;
    }

    /* Sidebar headings */

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
        font-family: Inter, Arial, sans-serif;
        font-weight: 700;
    }

    /* Widget headings */

    section[data-testid="stSidebar"]
    [data-testid="stWidgetLabel"] p {
        color: #DCE8F5 !important;
        font-weight: 600;
        font-size: 14px;
    }

    /* Navigation options */

    section[data-testid="stSidebar"]
    [role="radiogroup"] label {
        padding: 8px 10px !important;
        border-radius: 8px !important;
        margin-bottom: 3px !important;
        transition: background 0.2s ease;
    }

    section[data-testid="stSidebar"]
    [role="radiogroup"] label p {
        color: #E2E8F0 !important;
        font-size: 14px;
    }

    section[data-testid="stSidebar"]
    [role="radiogroup"] label:hover {
        background: #27486E !important;
    }

    /* Active navigation item */

    section[data-testid="stSidebar"]
    [role="radiogroup"] label:has(input:checked) {
        background: #2563EB !important;
    }

    section[data-testid="stSidebar"]
    [role="radiogroup"] label:has(input:checked) p {
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }

    /* Sidebar buttons only */

    section[data-testid="stSidebar"] button {
        border-radius: 9px !important;
    }

    section[data-testid="stSidebar"]
    [data-testid="stButton"] button {

        background: #2563EB !important;
        border: 1px solid #60A5FA !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }

    section[data-testid="stSidebar"]
    [data-testid="stButton"] button:hover {
        background: #1D4ED8 !important;
    }

    /* File upload area */

    section[data-testid="stSidebar"]
    [data-testid="stFileUploaderDropzone"] {
        background: #203E60 !important;
        border: 1px dashed #93C5FD !important;
        border-radius: 12px !important;
    }

    section[data-testid="stSidebar"]
    [data-testid="stFileUploaderDropzoneInstructions"]
    * {
        color: #DCE8F5 !important;
    }

    section[data-testid="stSidebar"]
    [data-testid="stFileUploaderDropzone"] button {
        background: #2563EB !important;
        color: white !important;
        border: 1px solid #60A5FA !important;
    }

    /* Sidebar captions */

    section[data-testid="stSidebar"]
    [data-testid="stCaptionContainer"] {
        color: #B9CFE7 !important;
    }

    /* Sidebar scrollbar */

    section[data-testid="stSidebar"] ::-webkit-scrollbar {
        width: 6px;
    }

    section[data-testid="stSidebar"]
    ::-webkit-scrollbar-thumb {
        background: #60A5FA;
        border-radius: 10px;
    }

    </style>
    """, unsafe_allow_html=True)

