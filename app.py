import base64
from pathlib import Path

import streamlit as st
from BANK_ACK_PIVOT import render_bank_ack_pivot_page
from PENDING_STATUS_PIVOT import render_pending_status_pivot_page


def _load_logo_b64():
    """Return the logo as a base64 data URI, or None if it isn't available."""
    logo_path = Path(__file__).parent / "logo.png"
    if logo_path.exists():
        encoded = base64.b64encode(logo_path.read_bytes()).decode()
        return f"data:image/png;base64,{encoded}"
    return None


LOGO_URI = _load_logo_b64()

# Page configuration
st.set_page_config(
    page_title="Gujarat State Cyber Cell",
    page_icon=LOGO_URI if LOGO_URI else "🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700;800&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
    /* ======================================================
       AURORA GLASS THEME — a mesmerizing, immersive palette
       ====================================================== */
    :root {
        --aurora-1: #7f5af0;   /* violet  */
        --aurora-2: #2cb1ff;   /* azure   */
        --aurora-3: #ff5d8f;   /* rose    */
        --aurora-4: #2cf6c3;   /* mint    */
        --ink:      #0c0e1a;   /* deep night */
        --glass:    rgba(255, 255, 255, 0.06);
        --glass-strong: rgba(255, 255, 255, 0.10);
        --stroke:   rgba(255, 255, 255, 0.14);
        --text:     #eef1ff;
        --text-soft: rgba(238, 241, 255, 0.72);
    }

    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Inter', sans-serif;
    }

    /* Living aurora backdrop that slowly drifts */
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 15% 20%, rgba(127, 90, 240, 0.45), transparent 45%),
            radial-gradient(circle at 85% 15%, rgba(44, 177, 255, 0.40), transparent 45%),
            radial-gradient(circle at 75% 85%, rgba(255, 93, 143, 0.38), transparent 45%),
            radial-gradient(circle at 20% 80%, rgba(44, 246, 195, 0.32), transparent 45%),
            var(--ink);
        background-size: 200% 200%;
        animation: auroraDrift 22s ease-in-out infinite;
    }

    @keyframes auroraDrift {
        0%   { background-position:   0% 0%,   100% 0%,   100% 100%,   0% 100%; }
        50%  { background-position: 100% 50%,    0% 50%,    0% 0%,    100% 0%; }
        100% { background-position:   0% 0%,   100% 0%,   100% 100%,   0% 100%; }
    }

    [data-testid="stHeader"] { background: transparent; }

    /* Floating glass content card */
    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 2.5rem;
        background: var(--glass);
        backdrop-filter: blur(26px) saturate(150%);
        -webkit-backdrop-filter: blur(26px) saturate(150%);
        border: 1px solid var(--stroke);
        border-radius: 26px;
        box-shadow: 0 30px 80px rgba(0, 0, 0, 0.45),
                    inset 0 1px 0 rgba(255, 255, 255, 0.12);
        margin: 2rem auto;
        max-width: 95%;
        color: var(--text);
    }

    /* Make general text readable on dark glass */
    .block-container, .block-container p, .block-container li,
    .block-container label, .block-container span,
    [data-testid="stMarkdownContainer"] {
        color: var(--text);
    }
    h1, h2, h3, h4, h5, h6 { color: var(--text) !important; font-family: 'Sora', sans-serif; }

    /* Header styling — animated gradient wordmark */
    .main-header {
        font-family: 'Sora', sans-serif;
        font-size: 3rem;
        font-weight: 800;
        letter-spacing: -0.5px;
        line-height: 1.15;
        background: linear-gradient(110deg, var(--aurora-1), var(--aurora-2), var(--aurora-4), var(--aurora-3), var(--aurora-1));
        background-size: 300% auto;
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1.2rem 0 1.6rem;
        margin-bottom: 1.5rem;
        animation: fadeInDown 0.9s ease, shimmer 8s linear infinite;
        filter: drop-shadow(0 6px 24px rgba(127, 90, 240, 0.35));
    }

    @keyframes shimmer {
        to { background-position: 300% center; }
    }

    @keyframes fadeInDown {
        from { opacity: 0; transform: translateY(-24px); }
        to   { opacity: 1; transform: translateY(0); }
    }

    /* Sidebar — frosted midnight glass */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(18, 20, 38, 0.85), rgba(12, 14, 26, 0.92));
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-right: 1px solid var(--stroke);
        padding: 2rem 1rem;
    }

    [data-testid="stSidebar"] .sidebar-header {
        font-family: 'Sora', sans-serif;
        font-size: 1.7rem;
        font-weight: 700;
        margin-bottom: 1.5rem;
        text-align: center;
        background: linear-gradient(110deg, var(--aurora-2), var(--aurora-4));
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    [data-testid="stSidebar"] * { color: var(--text) !important; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--text-soft) !important;
        font-size: 0.97rem;
    }

    /* Group title above the nav */
    [data-testid="stSidebar"] .stRadio > label {
        font-weight: 600;
        font-size: 0.78rem;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: var(--text-soft) !important;
        margin-bottom: 0.4rem;
    }
    /* Nav options as full-width pill cards */
    [data-testid="stSidebar"] .stRadio [role="radiogroup"] {
        gap: 0.45rem;
    }
    [data-testid="stSidebar"] .stRadio [role="radiogroup"] label {
        display: flex;
        align-items: center;
        width: 100%;
        background: var(--glass);
        border: 1px solid var(--stroke);
        border-radius: 12px;
        padding: 0.65rem 0.9rem;
        margin: 0;
        cursor: pointer;
        font-weight: 600;
        transition: all 0.25s ease;
    }
    [data-testid="stSidebar"] .stRadio [role="radiogroup"] label:hover {
        background: var(--glass-strong);
        border-color: var(--aurora-2);
        transform: translateX(3px);
    }
    /* Hide the default radio dot for a clean pill look */
    [data-testid="stSidebar"] .stRadio [role="radiogroup"] label > div:first-child {
        display: none;
    }
    /* Selected pill — glowing gradient */
    [data-testid="stSidebar"] .stRadio [role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(135deg, rgba(127,90,240,0.55), rgba(44,177,255,0.45));
        border-color: var(--aurora-2);
        box-shadow: 0 8px 22px rgba(44, 177, 255, 0.3);
        transform: translateX(3px);
    }
    [data-testid="stSidebar"] .stRadio [role="radiogroup"] label:has(input:checked) p {
        color: #ffffff !important;
        font-weight: 700;
    }

    /* Buttons — glowing gradient with sheen */
    .stButton>button {
        width: 100%;
        position: relative;
        overflow: hidden;
        background: linear-gradient(135deg, var(--aurora-1) 0%, var(--aurora-2) 100%);
        color: #fff;
        border: none;
        border-radius: 14px;
        padding: 0.8rem 1.5rem;
        font-family: 'Sora', sans-serif;
        font-size: 1.05rem;
        font-weight: 600;
        letter-spacing: 0.2px;
        transition: all 0.3s cubic-bezier(.2,.8,.2,1);
        box-shadow: 0 8px 26px rgba(127, 90, 240, 0.45);
    }
    .stButton>button::after {
        content: "";
        position: absolute;
        top: 0; left: -120%;
        width: 60%; height: 100%;
        background: linear-gradient(120deg, transparent, rgba(255,255,255,0.35), transparent);
        transform: skewX(-20deg);
        transition: left 0.6s ease;
    }
    .stButton>button:hover {
        transform: translateY(-3px) scale(1.01);
        box-shadow: 0 14px 38px rgba(44, 177, 255, 0.55);
    }
    .stButton>button:hover::after { left: 130%; }
    .stButton>button:active { transform: translateY(-1px) scale(0.99); }

    /* File uploader — dashed glow drop zone */
    [data-testid="stFileUploader"] {
        background: var(--glass);
        border-radius: 16px;
        padding: 1.25rem;
        border: 2px dashed rgba(127, 90, 240, 0.6);
        transition: all 0.3s ease;
    }
    [data-testid="stFileUploader"] label,
    [data-testid="stFileUploader"] label p {
        color: var(--text) !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
    }
    [data-testid="stFileUploader"]:hover {
        border-color: var(--aurora-2);
        background: var(--glass-strong);
        box-shadow: 0 0 0 4px rgba(44, 177, 255, 0.12),
                    0 10px 30px rgba(44, 177, 255, 0.18);
    }
    /* Inner drop zone — solid dark panel so contents pop */
    [data-testid="stFileUploaderDropzone"] {
        background: rgba(12, 14, 26, 0.55) !important;
        border: 1px solid var(--stroke) !important;
        border-radius: 12px !important;
    }
    [data-testid="stFileUploaderDropzone"] *,
    [data-testid="stFileUploaderDropzoneInstructions"] *,
    [data-testid="stFileUploaderDropzoneInstructions"] span,
    [data-testid="stFileUploaderDropzoneInstructions"] small {
        color: var(--text-soft) !important;
    }
    /* "Browse files" button — make it a clear, solid action */
    [data-testid="stFileUploaderDropzone"] button,
    [data-testid="stBaseButton-secondary"] {
        background: linear-gradient(135deg, var(--aurora-1), var(--aurora-2)) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        box-shadow: 0 6px 18px rgba(127, 90, 240, 0.45) !important;
        opacity: 1 !important;
        transition: all 0.25s ease;
    }
    [data-testid="stFileUploaderDropzone"] button:hover {
        box-shadow: 0 10px 26px rgba(44, 177, 255, 0.55) !important;
        transform: translateY(-1px);
    }
    /* Uploaded file chips */
    [data-testid="stFileUploaderFile"] { color: var(--text) !important; }
    [data-testid="stFileUploaderFile"] * { color: var(--text) !important; }

    /* Alerts — frosted, tinted glass */
    .stAlert {
        border-radius: 14px;
        border: 1px solid var(--stroke);
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
        animation: fadeIn 0.5s ease;
    }
    @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

    /* Expander */
    .streamlit-expanderHeader, [data-testid="stExpander"] summary {
        background: var(--glass);
        border: 1px solid var(--stroke);
        border-radius: 12px;
        font-weight: 600;
        color: var(--text) !important;
        transition: all 0.3s ease;
    }
    .streamlit-expanderHeader:hover, [data-testid="stExpander"] summary:hover {
        background: var(--glass-strong);
        border-color: var(--aurora-2);
    }
    [data-testid="stExpander"] {
        border: none;
        background: transparent;
    }

    /* Dataframe / tables */
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid var(--stroke);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: var(--glass);
        border: 1px solid var(--stroke);
        border-radius: 16px;
        padding: 1rem 1.2rem;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        box-shadow: 0 16px 40px rgba(127, 90, 240, 0.3);
    }
    [data-testid="stMetricValue"] {
        font-family: 'Sora', sans-serif;
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(110deg, var(--aurora-2), var(--aurora-4));
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    [data-testid="stMetricLabel"] { color: var(--text-soft) !important; }

    /* Inputs — glass fields with focus glow */
    .stSelectbox > div > div,
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stDateInput > div > div > input,
    [data-baseweb="select"] > div {
        background: var(--glass) !important;
        color: var(--text) !important;
        border-radius: 12px !important;
        border: 1px solid var(--stroke) !important;
        transition: all 0.3s ease;
    }
    .stSelectbox > div > div:focus-within,
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stDateInput > div > div > input:focus {
        border-color: var(--aurora-2) !important;
        box-shadow: 0 0 0 4px rgba(44, 177, 255, 0.18) !important;
    }

    /* Tabs */
    [data-baseweb="tab-list"] {
        gap: 0.4rem;
        border-bottom: 1px solid var(--stroke);
    }
    [data-baseweb="tab"] {
        background: transparent;
        color: var(--text-soft);
        border-radius: 10px 10px 0 0;
    }
    [aria-selected="true"][data-baseweb="tab"] {
        background: var(--glass-strong);
        color: var(--text) !important;
    }

    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, var(--aurora-1), var(--aurora-2), var(--aurora-4));
        border-radius: 10px;
    }

    /* Divider — glowing thread */
    hr {
        margin: 2rem 0;
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--aurora-2), var(--aurora-3), transparent);
        opacity: 0.7;
    }

    /* Section entrance animation */
    .element-container { animation: fadeInUp 0.6s ease; }
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(18px); }
        to   { opacity: 1; transform: translateY(0); }
    }

    /* Download button — emerald aurora */
    .stDownloadButton>button {
        background: linear-gradient(135deg, var(--aurora-4) 0%, var(--aurora-2) 100%);
        box-shadow: 0 8px 26px rgba(44, 246, 195, 0.4);
    }
    .stDownloadButton>button:hover {
        box-shadow: 0 14px 38px rgba(44, 246, 195, 0.6);
    }

    /* Status messages — tinted glass */
    .stSuccess {
        background: linear-gradient(135deg, rgba(44, 246, 195, 0.22), rgba(44, 177, 255, 0.18)) !important;
        border: 1px solid rgba(44, 246, 195, 0.4);
        color: var(--text) !important;
        border-radius: 14px;
    }
    .stWarning {
        background: linear-gradient(135deg, rgba(255, 191, 73, 0.22), rgba(255, 93, 143, 0.18)) !important;
        border: 1px solid rgba(255, 191, 73, 0.4);
        color: var(--text) !important;
        border-radius: 14px;
    }
    .stError {
        background: linear-gradient(135deg, rgba(255, 93, 143, 0.25), rgba(255, 80, 80, 0.18)) !important;
        border: 1px solid rgba(255, 93, 143, 0.45);
        color: var(--text) !important;
        border-radius: 14px;
    }
    .stInfo {
        background: linear-gradient(135deg, rgba(127, 90, 240, 0.22), rgba(44, 177, 255, 0.18)) !important;
        border: 1px solid rgba(127, 90, 240, 0.4);
        color: var(--text) !important;
        border-radius: 14px;
    }

    /* Custom scrollbar */
    ::-webkit-scrollbar { width: 10px; height: 10px; }
    ::-webkit-scrollbar-track { background: rgba(255,255,255,0.04); }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, var(--aurora-1), var(--aurora-2));
        border-radius: 10px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, var(--aurora-2), var(--aurora-4));
    }

    /* Brand bar — logo + wordmark */
    .brand-bar {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 1.4rem;
        padding: 0.8rem 0 0.4rem;
        animation: fadeInDown 0.9s ease;
    }
    .brand-logo {
        width: 110px;
        height: 110px;
        object-fit: contain;
        border-radius: 50%;
        padding: 6px;
        background: radial-gradient(circle at 50% 40%, rgba(255,255,255,0.12), transparent 70%);
        box-shadow: 0 0 0 1px var(--stroke),
                    0 10px 30px rgba(127, 90, 240, 0.35);
        animation: floatGlow 5s ease-in-out infinite;
    }
    @keyframes floatGlow {
        0%, 100% { transform: translateY(0); filter: drop-shadow(0 6px 18px rgba(44,177,255,0.35)); }
        50%      { transform: translateY(-7px); filter: drop-shadow(0 14px 28px rgba(127,90,240,0.5)); }
    }
    .brand-tagline {
        text-align: center;
        margin-top: -0.4rem;
        margin-bottom: 1.6rem;
        font-family: 'Inter', sans-serif;
        font-size: 0.95rem;
        letter-spacing: 4px;
        text-transform: uppercase;
        color: var(--text-soft);
        animation: fadeIn 1.2s ease;
    }
    @media (max-width: 680px) {
        .brand-bar { flex-direction: column; gap: 0.6rem; }
        .main-header { font-size: 2rem; }
    }
</style>
""", unsafe_allow_html=True)

# Main header — logo + wordmark
_logo_html = f'<img src="{LOGO_URI}" class="brand-logo" alt="logo">' if LOGO_URI else '🔐'
st.markdown(
    f'''
    <div class="brand-bar">
        {_logo_html}
        <div class="main-header">Gujarat State<br>Cyber Cell</div>
    </div>
    <div class="brand-tagline">Cyber Centre of Excellence &middot; Data Pivot Tool</div>
    ''',
    unsafe_allow_html=True
)

# Sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-header">📊 Navigation</div>', unsafe_allow_html=True)

    page = st.radio(
        "Select Report Type",
        ["🏦 Bank ACK Pivot", "⏱️ Pending Status Pivot"],
        index=0,
        help="Choose which pivot report you want to generate"
    )

    st.markdown("---")

    # Quick reference — compact, inside an expander to avoid clutter
    with st.expander("ℹ️  About the reports"):
        st.markdown("""
        🏦 **Bank ACK Pivot** — ZIP file as master data source
        ⏱️ **Pending Status Pivot** — pending ZIP plus Status Wise pending time
        """)

    with st.expander("❓  Quick help"):
        st.markdown("""
        **Steps**
        1. Upload your data files
        2. Select column mappings
        3. Apply filters (optional)
        4. Generate &amp; download the report

        **Features**
        - Smart disputed amount matching
        - Real-time pending time calculation
        - Amount &amp; date-range filtering
        - Multiple export formats
        """)

    st.markdown("---")
    st.warning("🔒 Authorized personnel only")
    st.caption("Cyber Centre of Excellence · v2.0")

# Main content area
if page == "🏦 Bank ACK Pivot":
    render_bank_ack_pivot_page()
elif page == "⏱️ Pending Status Pivot":
    render_pending_status_pivot_page()
