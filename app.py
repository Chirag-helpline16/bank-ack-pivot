import base64
from pathlib import Path

import streamlit as st

from BANK_ACK_PIVOT import render_bank_ack_pivot_page
from PENDING_STATUS_PIVOT import render_pending_status_pivot_page


def _load_logo_b64():
    """Return the logo as a base64 data URI, or None if it is not available."""
    logo_path = Path(__file__).parent / "logo.png"
    if logo_path.exists():
        encoded = base64.b64encode(logo_path.read_bytes()).decode()
        return f"data:image/png;base64,{encoded}"
    return None


LOGO_URI = _load_logo_b64()

WORKFLOWS = {
    "Bank ACK Pivot": {
        "eyebrow": "Bank acknowledgement operations",
        "title": "Resolve bank ACK pivots with clarity and control.",
        "body": (
            "A focused reporting console for bank-wise ACK grouping, "
            "disputed amount validation, pending-time calculation, and export-ready output."
        ),
        "stats": [
            ("3", "Source files"),
            ("Auto", "Column memory"),
            ("XLSX", "Clean exports"),
        ],
        "cards": [
            ("ACK", "Bank reconciliation", "Grouped by bank and acknowledgement"),
            ("AMT", "Disputed amount", "Layerwise validation"),
            ("TIME", "Pending time", "Status-wise ageing"),
        ],
    },
    "Pending Status Pivot": {
        "eyebrow": "Pending status operations",
        "title": "Track pending ACK status with executive precision.",
        "body": (
            "A streamlined workspace for pending ZIP analysis, ACK filtering, "
            "status matching, and bank-wise pending-time summaries."
        ),
        "stats": [
            ("2", "Source files"),
            ("ACK", "Optional filter"),
            ("Live", "Time ageing"),
        ],
        "cards": [
            ("ZIP", "Pending source", "Bank-wise transaction import"),
            ("ACK", "Status match", "Complaint date alignment"),
            ("OUT", "Ready output", "WhatsApp and Excel views"),
        ],
    },
}


st.set_page_config(
    page_title="Gujarat State Cyber Cell",
    page_icon=LOGO_URI if LOGO_URI else "G",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
    :root {
        --page: #f3effb;
        --surface: #ffffff;
        --surface-soft: #f7f6fa;
        --ink: #101114;
        --ink-soft: #5f626d;
        --ink-faint: #8a8d98;
        --line: #e7e4ed;
        --line-strong: #d6d1df;
        --violet: #7c3aed;
        --violet-dark: #5b21b6;
        --teal: #0f9f8f;
        --amber: #f5a524;
        --danger: #d92d20;
        --shadow: 0 28px 70px rgba(25, 18, 46, 0.18);
    }

    * {
        box-sizing: border-box;
        letter-spacing: 0;
    }

    html, body, [data-testid="stAppViewContainer"] {
        font-family: "Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        color: var(--ink);
        background:
            linear-gradient(180deg, rgba(255, 255, 255, 0.56), rgba(255, 255, 255, 0) 34rem),
            var(--page);
        overflow-x: clip;
        overflow-y: auto;
    }

    html,
    body,
    [data-testid="stApp"],
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        min-height: 100%;
        height: auto !important;
        overflow-y: auto !important;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    #MainMenu,
    footer {
        display: none;
    }

    .block-container,
    [data-testid="stMainBlockContainer"] {
        width: min(1420px, calc(100vw - 64px));
        max-width: min(1420px, calc(100vw - 64px));
        margin: 3.5rem auto 4rem;
        padding: 2rem 4.4rem 4rem;
        background: var(--surface);
        border: 1px solid rgba(255, 255, 255, 0.7);
        border-radius: 30px;
        box-shadow:
            -26px 32px 48px rgba(10, 10, 12, 0.24),
            0 0 0 14px #07070a,
            var(--shadow);
        overflow: visible;
    }

    .block-container p,
    .block-container li,
    .block-container label,
    [data-testid="stMarkdownContainer"] {
        color: var(--ink-soft);
        font-size: 0.96rem;
        line-height: 1.55;
    }

    h1, h2, h3, h4, h5, h6 {
        color: var(--ink) !important;
        font-family: "Inter", system-ui, sans-serif !important;
        font-weight: 800 !important;
        letter-spacing: 0 !important;
    }

    h1 {
        font-size: 2.05rem !important;
        line-height: 1.15 !important;
        margin: 0.85rem 0 0.55rem !important;
    }

    h2 {
        font-size: 1.45rem !important;
    }

    h3 {
        font-size: 1.12rem !important;
        margin-top: 1.5rem !important;
    }

    h4 {
        font-size: 0.98rem !important;
        color: var(--ink-soft) !important;
    }

    .top-navigation {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.25rem;
        min-height: 58px;
        margin-bottom: 1.15rem;
    }

    .brand-lockup {
        display: flex;
        align-items: center;
        gap: 0.78rem;
        min-width: 240px;
    }

    .brand-lockup img,
    .logo-fallback {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        object-fit: contain;
        background: #ffffff;
        border: 1px solid var(--line);
        box-shadow: 0 10px 24px rgba(16, 17, 20, 0.1);
    }

    .logo-fallback {
        display: grid;
        place-items: center;
        font-weight: 800;
        color: var(--violet);
    }

    .brand-name {
        color: var(--ink);
        font-size: 1rem;
        font-weight: 800;
        line-height: 1.12;
    }

    .brand-subtitle {
        color: var(--ink-faint);
        font-size: 0.76rem;
        font-weight: 600;
        margin-top: 0.12rem;
    }

    .nav-status {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.55rem;
        flex-wrap: wrap;
        color: var(--ink-faint);
        font-size: 0.86rem;
        font-weight: 600;
    }

    .nav-status span {
        padding: 0.46rem 0.78rem;
        border: 1px solid var(--line);
        border-radius: 999px;
        background: rgba(247, 246, 250, 0.85);
    }

    .secure-pill {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-width: 154px;
        min-height: 38px;
        padding: 0.55rem 0.95rem;
        border-radius: 999px;
        background: var(--ink);
        color: #ffffff;
        font-size: 0.84rem;
        font-weight: 700;
        box-shadow: 0 12px 28px rgba(16, 17, 20, 0.18);
    }

    .workspace-hero {
        display: grid;
        grid-template-columns: minmax(0, 1fr) minmax(320px, 0.82fr);
        align-items: center;
        gap: 1.25rem;
        min-height: 205px;
        margin-top: 0.8rem;
        padding: 0.85rem 0 0.95rem;
        border-top: 1px solid var(--line);
        border-bottom: 1px solid var(--line);
    }

    .hero-copy {
        max-width: 575px;
    }

    .hero-eyebrow {
        margin-bottom: 0.45rem;
        color: var(--violet-dark);
        font-size: 0.78rem;
        font-weight: 800;
        text-transform: uppercase;
    }

    .hero-title {
        margin: 0;
        color: var(--ink);
        font-size: 2.05rem;
        line-height: 1.08;
        font-weight: 800;
    }

    .hero-body {
        max-width: 520px;
        margin: 0.62rem 0 0.8rem;
        color: var(--ink-soft);
        font-size: 0.93rem;
        line-height: 1.5;
    }

    .hero-stats {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        max-width: 530px;
        border-top: 1px solid var(--line);
        border-bottom: 1px solid var(--line);
    }

    .hero-stat {
        padding: 0.55rem 0.9rem 0.55rem 0;
    }

    .hero-stat + .hero-stat {
        padding-left: 1rem;
        border-left: 1px solid var(--line);
    }

    .hero-stat strong {
        display: block;
        color: var(--ink);
        font-size: 1.12rem;
        font-weight: 800;
    }

    .hero-stat span {
        display: block;
        margin-top: 0.18rem;
        color: var(--ink-faint);
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
    }

    .hero-visual {
        position: relative;
        min-height: 205px;
        overflow: hidden;
    }

    .rig-line {
        position: absolute;
        top: -36px;
        width: 2px;
        height: 160px;
        background: repeating-linear-gradient(
            180deg,
            rgba(120, 111, 96, 0.62) 0,
            rgba(120, 111, 96, 0.62) 8px,
            rgba(120, 111, 96, 0.22) 8px,
            rgba(120, 111, 96, 0.22) 14px
        );
    }

    .rig-line.one {
        right: 64%;
        height: 210px;
    }

    .rig-line.two {
        right: 32%;
        height: 155px;
    }

    .rig-line.three {
        right: 8%;
        height: 220px;
    }

    .statement-card {
        position: absolute;
        width: 150px;
        min-height: 96px;
        padding: 0.7rem;
        border-radius: 8px;
        box-shadow: 0 28px 58px rgba(16, 17, 20, 0.17);
        transform-origin: center top;
    }

    .statement-card::before {
        content: "";
        position: absolute;
        top: -14px;
        left: 50%;
        width: 24px;
        height: 24px;
        border: 2px solid rgba(110, 101, 88, 0.65);
        border-bottom-color: transparent;
        border-left-color: transparent;
        border-radius: 50%;
        transform: translateX(-50%) rotate(-20deg);
    }

    .statement-card.card-one {
        top: 0;
        right: 16%;
        background: linear-gradient(142deg, #ffffff 0%, #f7f2ff 58%, #edd6ff 100%);
        border: 1px solid #e6ddf4;
        transform: rotate(12deg);
    }

    .statement-card.card-two {
        top: 92px;
        right: 45%;
        background: #07070a;
        color: #ffffff;
        transform: rotate(-42deg);
    }

    .statement-card.card-three {
        top: 108px;
        right: 0;
        background:
            radial-gradient(circle at 78% 36%, rgba(124, 58, 237, 0.92), transparent 30%),
            radial-gradient(circle at 70% 56%, rgba(245, 165, 36, 0.92), transparent 25%),
            #111114;
        color: #ffffff;
        transform: rotate(16deg);
        border-right: 3px solid var(--violet);
    }

    .statement-card.card-two .card-muted,
    .statement-card.card-three .card-muted {
        color: rgba(255, 255, 255, 0.68);
    }

    .card-code {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.5rem;
        margin-bottom: 1rem;
        font-size: 0.62rem;
        font-weight: 800;
        text-transform: uppercase;
    }

    .card-chip {
        width: 22px;
        height: 17px;
        border: 1px solid currentColor;
        border-radius: 4px;
        opacity: 0.62;
    }

    .card-title {
        color: inherit;
        font-size: 0.72rem;
        font-weight: 800;
        line-height: 1.22;
    }

    .card-muted {
        margin-top: 0.38rem;
        color: var(--ink-faint);
        font-size: 0.6rem;
        font-weight: 600;
        line-height: 1.35;
    }

    .card-dots {
        display: flex;
        justify-content: flex-end;
        gap: 0.25rem;
        margin-top: 0.75rem;
    }

    .card-dot {
        width: 17px;
        height: 17px;
        border-radius: 50%;
        background: var(--amber);
        opacity: 0.92;
    }

    .card-dot.alt {
        margin-right: -0.58rem;
        background: #ef4444;
    }

    .workflow-selector-label {
        margin: 1rem 0 0.65rem;
        color: var(--ink-faint);
        font-size: 0.76rem;
        font-weight: 800;
        text-transform: uppercase;
    }

    div[data-testid="stRadio"] > label {
        display: none;
    }

    div[data-testid="stRadio"] [role="radiogroup"] {
        display: grid;
        grid-template-columns: repeat(2, minmax(220px, 1fr));
        gap: 0.75rem;
        width: min(760px, 100%);
        padding: 0;
        border: 0;
        border-radius: 0;
        background: transparent;
        box-shadow: none;
    }

    div[data-testid="stRadio"] [role="radiogroup"] label {
        min-height: 62px;
        margin: 0;
        padding: 1rem 1.15rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--surface-soft);
        color: var(--ink-soft) !important;
        font-weight: 800;
        cursor: pointer;
        transition: background 0.18s ease, color 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    }

    div[data-testid="stRadio"] [role="radiogroup"] label > div:first-child {
        display: none;
    }

    div[data-testid="stRadio"] [role="radiogroup"] label p {
        color: inherit !important;
        font-size: 1rem !important;
        font-weight: 800 !important;
    }

    div[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {
        background: var(--ink);
        color: #ffffff !important;
        border-color: var(--ink);
        box-shadow: 0 14px 30px rgba(16, 17, 20, 0.16);
    }

    .workflow-divider {
        margin: 0.95rem 0 0.45rem;
        border: none;
        height: 1px;
        background: var(--line);
    }

    .stAlert {
        border-radius: 8px;
        border: 1px solid var(--line);
        background: var(--surface-soft);
    }

    .stSuccess {
        border-color: rgba(15, 159, 143, 0.28);
        background: rgba(15, 159, 143, 0.08) !important;
    }

    .stInfo {
        border-color: rgba(124, 58, 237, 0.24);
        background: rgba(124, 58, 237, 0.07) !important;
    }

    .stWarning {
        border-color: rgba(245, 165, 36, 0.34);
        background: rgba(245, 165, 36, 0.1) !important;
    }

    .stError {
        border-color: rgba(217, 45, 32, 0.28);
        background: rgba(217, 45, 32, 0.08) !important;
    }

    .stButton > button,
    .stDownloadButton > button {
        min-height: 42px;
        border: 1px solid var(--ink) !important;
        border-radius: 999px !important;
        background: var(--ink) !important;
        color: #ffffff !important;
        font-weight: 800 !important;
        box-shadow: 0 14px 28px rgba(16, 17, 20, 0.16);
        transition: transform 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
    }

    .stButton > button[kind="primary"],
    .stButton > button[kind="primary"] *,
    .stDownloadButton > button,
    .stDownloadButton > button * {
        color: #ffffff !important;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        transform: translateY(-1px);
        background: #000000 !important;
        box-shadow: 0 18px 34px rgba(16, 17, 20, 0.22);
    }

    .stButton > button[kind="secondary"],
    [data-testid="stBaseButton-secondary"] {
        border-color: var(--line-strong) !important;
        background: #ffffff !important;
        color: var(--ink) !important;
        box-shadow: none !important;
    }

    .stButton > button[kind="secondary"]:hover,
    [data-testid="stBaseButton-secondary"]:hover {
        background: var(--surface-soft) !important;
        border-color: var(--ink) !important;
        box-shadow: none !important;
    }

    [data-testid="stFileUploader"] {
        padding: 1rem;
        border: 1px dashed var(--line-strong);
        border-radius: 8px;
        background: var(--surface-soft);
    }

    [data-testid="stFileUploaderDropzone"] {
        min-height: 124px;
        border: 1px solid var(--line) !important;
        border-radius: 8px !important;
        background: #ffffff !important;
    }

    [data-testid="stFileUploader"] label p {
        color: var(--ink) !important;
        font-weight: 800 !important;
    }

    [data-testid="stFileUploaderDropzoneInstructions"] * {
        color: var(--ink-soft) !important;
    }

    .stSelectbox > div > div,
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stDateInput > div > div > input,
    textarea,
    [data-baseweb="select"] > div {
        min-height: 42px;
        border: 1px solid var(--line-strong) !important;
        border-radius: 8px !important;
        background: #ffffff !important;
        color: var(--ink) !important;
        box-shadow: none !important;
    }

    .stSelectbox > div > div:focus-within,
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stDateInput > div > div > input:focus,
    textarea:focus {
        border-color: var(--violet) !important;
        box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.1) !important;
    }

    [data-testid="stExpander"] {
        border: 1px solid var(--line);
        border-radius: 8px;
        background: #ffffff;
        overflow: hidden;
    }

    [data-testid="stExpander"] summary {
        min-height: 48px;
        background: var(--surface-soft);
        color: var(--ink) !important;
        font-weight: 800;
    }

    [data-testid="stMetric"] {
        min-height: 108px;
        padding: 1rem 1.1rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--surface-soft);
    }

    [data-testid="stMetricLabel"] {
        color: var(--ink-faint) !important;
        font-weight: 800;
    }

    [data-testid="stMetricValue"] {
        color: var(--ink) !important;
        font-size: 1.75rem !important;
        font-weight: 800 !important;
    }

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid var(--line);
        border-radius: 8px;
        overflow: hidden;
        box-shadow: none;
    }

    hr {
        margin: 1.8rem 0;
        border: none;
        height: 1px;
        background: var(--line);
    }

    code {
        border-radius: 6px;
        background: var(--surface-soft) !important;
        color: var(--violet-dark) !important;
    }

    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }

    ::-webkit-scrollbar-track {
        background: #eeeaf6;
    }

    ::-webkit-scrollbar-thumb {
        background: #c8c1d8;
        border-radius: 999px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: #a79dbd;
    }

    @media (max-width: 1060px) {
        .block-container,
        [data-testid="stMainBlockContainer"] {
            width: min(100vw - 32px, 100%);
            max-width: min(100vw - 32px, 100%);
            padding: 1.4rem 1.4rem 3rem;
            border-radius: 20px;
            box-shadow:
                0 0 0 8px #07070a,
                0 24px 48px rgba(25, 18, 46, 0.18);
        }

        .top-navigation {
            align-items: flex-start;
            flex-direction: column;
        }

        .nav-status {
            justify-content: flex-start;
        }

        .workspace-hero {
            grid-template-columns: 1fr;
            gap: 1rem;
            min-height: auto;
            padding-top: 1.5rem;
        }

        .hero-title {
            font-size: 2.55rem;
            line-height: 1.08;
        }

        .hero-visual {
            min-height: 310px;
        }

        .statement-card {
            width: 190px;
        }
    }

    @media (max-width: 700px) {
        [data-testid="stApp"],
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            width: 100vw !important;
            min-width: 0 !important;
            overflow-x: clip !important;
            overflow-y: auto !important;
        }

        .block-container,
        [data-testid="stMainBlockContainer"] {
            width: calc(100vw - 58px) !important;
            max-width: calc(100vw - 58px) !important;
            min-width: 0 !important;
            margin: 1.35rem auto 2rem !important;
            padding: 1rem 0.95rem 2rem;
            box-shadow:
                0 0 0 5px #07070a,
                0 18px 38px rgba(25, 18, 46, 0.16);
        }

        .brand-lockup {
            min-width: 0;
            width: 100%;
        }

        .nav-status {
            display: grid;
            grid-template-columns: 1fr;
            width: 100%;
        }

        .nav-status span,
        .secure-pill {
            width: 100%;
            text-align: center;
        }

        .hero-copy,
        .hero-body,
        .hero-title {
            max-width: 100%;
            min-width: 0;
        }

        .hero-title {
            font-size: 1.86rem;
            overflow-wrap: break-word;
        }

        .hero-stats {
            grid-template-columns: 1fr;
        }

        .hero-stat + .hero-stat {
            padding-left: 0;
            border-left: 0;
            border-top: 1px solid var(--line);
        }

        .hero-visual {
            min-height: 520px;
        }

        .rig-line.one,
        .rig-line.two,
        .rig-line.three {
            display: none;
        }

        .statement-card {
            left: 50%;
            right: auto;
        }

        .statement-card.card-one {
            top: 20px;
            transform: translateX(-50%) rotate(4deg);
        }

        .statement-card.card-two {
            top: 180px;
            transform: translateX(-50%) rotate(-5deg);
        }

        .statement-card.card-three {
            top: 342px;
            transform: translateX(-50%) rotate(3deg);
        }
    }
</style>
""",
    unsafe_allow_html=True,
)


def _logo_markup():
    if LOGO_URI:
        return f'<img src="{LOGO_URI}" alt="Gujarat State Cyber Cell logo">'
    return '<div class="logo-fallback">G</div>'


def _render_workspace_header(active_page):
    workflow = WORKFLOWS[active_page]
    stats_html = "".join(
        f"<div class='hero-stat'><strong>{value}</strong><span>{label}</span></div>"
        for value, label in workflow["stats"]
    )
    cards_html = "".join(
        (
            f'<div class="statement-card card-{idx}">'
            f'<div class="card-code"><span>{code}</span><span class="card-chip"></span></div>'
            f'<div class="card-title">{title}</div>'
            f'<div class="card-muted">{detail}</div>'
            '<div class="card-dots"><span class="card-dot alt"></span><span class="card-dot"></span></div>'
            '</div>'
        )
        for idx, (code, title, detail) in zip(("one", "two", "three"), workflow["cards"])
    )

    st.markdown(
        (
            '<div class="top-navigation">'
            '<div class="brand-lockup">'
            f'{_logo_markup()}'
            '<div>'
            '<div class="brand-name">Gujarat State Cyber Cell</div>'
            '<div class="brand-subtitle">Cyber Centre of Excellence</div>'
            '</div>'
            '</div>'
            '<div class="nav-status">'
            '<span>Secure reporting</span>'
            '<span>Local processing</span>'
            '<span>Export ready</span>'
            '</div>'
            '<div class="secure-pill">Authorized Console</div>'
            '</div>'
            '<section class="workspace-hero">'
            '<div class="hero-copy">'
            f'<div class="hero-eyebrow">{workflow["eyebrow"]}</div>'
            f'<h1 class="hero-title">{workflow["title"]}</h1>'
            f'<p class="hero-body">{workflow["body"]}</p>'
            f'<div class="hero-stats">{stats_html}</div>'
            '</div>'
            '<div class="hero-visual" aria-hidden="true">'
            '<span class="rig-line one"></span>'
            '<span class="rig-line two"></span>'
            '<span class="rig-line three"></span>'
            f'{cards_html}'
            '</div>'
            '</section>'
        ),
        unsafe_allow_html=True,
    )


if "active_workflow" not in st.session_state:
    st.session_state.active_workflow = "Bank ACK Pivot"

_render_workspace_header(st.session_state.active_workflow)

st.markdown('<div class="workflow-selector-label">Report Pages</div>', unsafe_allow_html=True)
nav_col1, nav_col2, nav_spacer = st.columns([1, 1, 2.1])
with nav_col1:
    if st.button(
        "Bank ACK Pivot",
        key="open_bank_ack_page",
        type="primary" if st.session_state.active_workflow == "Bank ACK Pivot" else "secondary",
        use_container_width=True,
    ):
        st.session_state.active_workflow = "Bank ACK Pivot"
        st.rerun()

with nav_col2:
    if st.button(
        "Pending Status Pivot",
        key="open_pending_status_page",
        type="primary" if st.session_state.active_workflow == "Pending Status Pivot" else "secondary",
        use_container_width=True,
    ):
        st.session_state.active_workflow = "Pending Status Pivot"
        st.rerun()

page = st.session_state.active_workflow
st.markdown('<hr class="workflow-divider">', unsafe_allow_html=True)

if page == "Bank ACK Pivot":
    render_bank_ack_pivot_page()
elif page == "Pending Status Pivot":
    render_pending_status_pivot_page()
