# ============================================================
# OLIST OPERATIONS DASHBOARD
# Team 2 - Pandas Pioneers
#
# UI redesigned from the Stitch mock-up
# (Indigo / Emerald design system, Space Grotesk + Instrument Sans).
# All data logic, the statistical test and the Groq AI helpers
# are unchanged - only the presentation layer was rebuilt.
# ============================================================

import base64
import html
import random
import time
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats


# ============================================================
# 1. PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Olist Operations Dashboard",
    page_icon="📦",
    layout="wide",
)


# ============================================================
# 2. DESIGN TOKENS (taken from the Stitch tailwind config)
# ============================================================

C = {
    "primary": "#1F108E",
    "primary_container": "#3730A3",
    "primary95": "#F2EFFF",
    "green": "#00A572",
    "green_dark": "#006C49",
    "green_container": "#6CF8BB",
    "orange": "#D87747",
    "orange_container": "#FFDBCC",
    "red": "#BA1A1A",
    "red_container": "#FFDAD6",
    "ink": "#191C1F",
    "muted": "#464553",
    "outline": "#C8C4D5",
    "grid": "#E1E2E6",
    "surface": "#F8F9FD",
    "surface_low": "#F2F3F7",
}

FONT_HEAD = "Space Grotesk, sans-serif"
FONT_BODY = "Instrument Sans, sans-serif"
FONT_MONO = "Space Mono, monospace"

DELAY_COLORS = {
    "On time": C["green"],
    "1-7 days late": C["orange"],
    "8-30 days late": C["red"],
    "30+ days late": "#7A1450",
}

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
ROBOT_PATH = ASSETS_DIR / "robot.png"


# ============================================================
# 3. CUSTOM UI / CSS
# ============================================================

st.markdown(
    """
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=block');

    /* ---------- BASE ---------- */

    .stApp,
    [data-testid="stAppViewContainer"] {
        background: #F8F9FD !important;
        font-family: 'Instrument Sans', sans-serif;
        color: #191C1F;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        max-width: 1440px !important;
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
    }

    footer { visibility: hidden; }

    .ms {
        font-family: 'Material Symbols Outlined';
        font-weight: normal;
        font-style: normal;
        font-size: 20px;
        line-height: 1;
        display: inline-block;
        width: 1em;
        height: 1em;
        overflow: hidden;
        white-space: nowrap;
        direction: ltr;
        vertical-align: middle;
        font-feature-settings: 'liga';
    }
    .ms.fill { font-variation-settings: 'FILL' 1; }

    .stApp h1, .stApp h2, .stApp h3 {
        font-family: 'Space Grotesk', sans-serif !important;
        color: #191C1F !important;
        -webkit-text-fill-color: #191C1F !important;
        letter-spacing: -0.2px;
    }


    /* ---------- SIDEBAR ---------- */

    [data-testid="stSidebar"] {
        background: #F2F3F7 !important;
        border-right: 1px solid rgba(200, 196, 213, 0.6) !important;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.2rem !important;
    }

    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p {
        color: #464553 !important;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 1.1rem;
    }
    .brand-mark {
        width: 40px; height: 40px;
        border-radius: 12px;
        background: #1F108E;
        color: #fff;
        display: flex; align-items: center; justify-content: center;
        box-shadow: 0 1px 3px rgba(31, 16, 142, 0.25);
    }
    .brand-name {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600; font-size: 18px; line-height: 1.15;
        color: #191C1F;
    }
    .brand-sub { font-size: 11px; color: #464553; }

    .side-label {
        font-size: 12px; font-weight: 600;
        color: #464553;
        letter-spacing: 0.4px;
        text-transform: uppercase;
        margin: 0.6rem 0 0.35rem 0.3rem;
    }

    /* radio -> pill navigation with icons */
    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 6px;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        padding: 0.62rem 0.9rem !important;
        border-radius: 12px !important;
        transition: background-color .12s ease-out;
        width: 100%;
        align-items: center;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
        display: none !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background-color: #EDEEF2 !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label p {
        font-weight: 600 !important;
        font-size: 14px !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label::before {
        font-family: 'Material Symbols Outlined';
        font-size: 20px;
        margin-right: 10px;
        color: #464553;
        content: 'dashboard';
        font-feature-settings: 'liga';
    }
    [data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(2)::before { content: 'science'; }
    [data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(3)::before { content: 'storefront'; }
    [data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(4)::before { content: 'cleaning_services'; }
    [data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(5)::before { content: 'smart_toy'; }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background-color: #1F108E !important;
        box-shadow: 0 1px 3px rgba(31, 16, 142, 0.3);
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked)::before {
        color: #FFFFFF;
        font-variation-settings: 'FILL' 1;
    }

    /* robot card in sidebar */
    .robot-card {
        background: #F2EFFF;
        border: 1px solid rgba(31, 16, 142, 0.25);
        border-radius: 16px;
        padding: 12px;
        display: flex; align-items: center; gap: 10px;
        margin: 0.9rem 0 0.4rem 0;
    }
    .robot-card img {
        width: 48px; height: 48px;
        border-radius: 12px;
        object-fit: cover;
        border: 1px solid rgba(31, 16, 142, 0.2);
    }
    .robot-card .t {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600; font-size: 16px; color: #1F108E; line-height: 1.2;
    }
    .robot-card .s { font-size: 12px; color: #464553; }
    .online-dot {
        display: inline-block; width: 8px; height: 8px; border-radius: 50%;
        background: #00A572; margin-right: 5px;
    }

    /* sidebar filter inputs */
    [data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"],
    [data-testid="stSidebar"] [data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid #C8C4D5 !important;
        border-radius: 12px !important;
    }
    [data-testid="stSidebar"] [data-testid="stDateInput"] input,
    [data-testid="stSidebar"] [data-baseweb="select"] input {
        background-color: #FFFFFF !important;
        color: #191C1F !important;
    }
    [data-testid="stSidebar"] span[data-baseweb="tag"] {
        background-color: #F2EFFF !important;
        color: #1F108E !important;
        border-radius: 8px !important;
    }


    /* ---------- HERO BANNER ---------- */

    .hero {
        background: linear-gradient(115deg, #3730A3 0%, #1F108E 100%);
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 1.1rem;
        display: flex; flex-wrap: wrap;
        align-items: center; justify-content: space-between; gap: 16px;
        box-shadow: 0 8px 22px rgba(31, 16, 142, 0.18);
        position: relative; overflow: hidden;
    }
    .hero::after {
        content: '';
        position: absolute; right: -60px; top: -80px;
        width: 260px; height: 260px; border-radius: 50%;
        background: radial-gradient(circle, rgba(0,165,114,0.35) 0%, rgba(0,165,114,0) 70%);
        pointer-events: none;
    }
    .hero-left { position: relative; z-index: 1; max-width: 760px; }
    .hero-pill {
        display: inline-flex; align-items: center; gap: 6px;
        background: rgba(255, 255, 255, 0.15);
        color: #FFFFFF;
        font-size: 11px; font-weight: 600;
        padding: 4px 12px; border-radius: 999px;
        margin-bottom: 10px;
    }
    .hero-pill .dot {
        width: 8px; height: 8px; border-radius: 50%; background: #00A572;
    }
    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        color: #FFFFFF;
        font-size: 2.2rem; font-weight: 700; line-height: 1.15;
        letter-spacing: -0.5px;
        margin-bottom: 6px;
    }
    .hero-sub { color: rgba(255,255,255,0.9); font-size: 15px; line-height: 1.5; }
    .hero-right {
        position: relative; z-index: 1;
        display: flex; align-items: center; gap: 12px;
    }
    .hero-badge {
        font-family: 'Space Mono', monospace;
        font-size: 13px;
        padding: 8px 14px;
        border-radius: 12px;
        background: #006C49; color: #FFFFFF;
        white-space: nowrap;
    }
    .hero-badge.neutral { background: rgba(255,255,255,0.15); }
    .hero-badge.warn { background: #D87747; }
    .hero-avatar {
        width: 84px; height: 84px; border-radius: 16px; object-fit: cover;
        border: 2px solid rgba(255,255,255,0.35);
        background: #fff;
    }


    /* ---------- KPI CARDS ---------- */

    .kpi-grid {
        display: grid; gap: 16px;
        margin-bottom: 1.2rem;
    }
    .kpi-grid.cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
    .kpi-grid.cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    @media (max-width: 1200px) { .kpi-grid.cols-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 760px)  { .kpi-grid.cols-4, .kpi-grid.cols-3 { grid-template-columns: 1fr; } }

    .kpi {
        background: #FFFFFF;
        border: 1px solid rgba(200, 196, 213, 0.6);
        border-radius: 16px;
        padding: 20px 22px;
        box-shadow: 0 1px 3px rgba(25, 28, 31, 0.06);
        display: flex; flex-direction: column; justify-content: space-between;
        gap: 14px; min-height: 142px;
    }
    .kpi-top { display: flex; align-items: center; justify-content: space-between; }
    .kpi-label { font-size: 12px; font-weight: 500; color: #464553; letter-spacing: .2px; }
    .kpi-icon {
        width: 36px; height: 36px; border-radius: 12px;
        display: flex; align-items: center; justify-content: center;
    }
    .tone-primary { background: #F2EFFF; color: #1F108E; }
    .tone-good    { background: #6CF8BB; color: #002114; }
    .tone-warn    { background: #FFDBCC; color: #351000; }
    .tone-bad     { background: #FFDAD6; color: #410002; }

    .kpi-value {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 28px; font-weight: 700; line-height: 1.15;
        color: #191C1F; white-space: nowrap;
        font-variant-numeric: tabular-nums;
    }
    .kpi-value.primary { color: #1F108E; }
    .kpi-value.bad { color: #BA1A1A; }
    .kpi-value.good { color: #006C49; }

    .chip {
        display: inline-block; margin-top: 8px;
        font-size: 11px; font-weight: 500;
        padding: 3px 10px; border-radius: 999px;
        white-space: nowrap;
        font-variant-numeric: tabular-nums;
    }
    .chip-good    { background: #6CF8BB; color: #002114; }
    .chip-bad     { background: #FFDAD6; color: #410002; }
    .chip-primary { background: #F2EFFF; color: #1F108E; }
    .chip-neutral { background: transparent; color: #464553; padding-left: 0; font-family: 'Space Mono', monospace; font-size: 12px; }


    /* ---------- INSIGHT STRIP ---------- */

    .insight-grid {
        display: grid; gap: 16px;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        margin-bottom: 1.2rem;
    }
    @media (max-width: 900px) { .insight-grid { grid-template-columns: 1fr; } }
    .insight {
        border-radius: 16px; padding: 16px 18px;
        display: flex; gap: 14px; align-items: flex-start;
        border: 1px solid transparent;
    }
    .insight.bad     { background: rgba(255, 218, 214, 0.55); border-color: rgba(186, 26, 26, 0.18); }
    .insight.primary { background: #F2EFFF; border-color: rgba(31, 16, 142, 0.18); }
    .insight.warn    { background: rgba(255, 219, 204, 0.6); border-color: rgba(216, 119, 71, 0.3); }
    .insight .ic { flex-shrink: 0; margin-top: 2px; }
    .insight.bad .ic { color: #BA1A1A; }
    .insight.primary .ic { color: #1F108E; }
    .insight.warn .ic { color: #511C00; }
    .insight .k { font-size: 12px; font-weight: 600; color: #464553; text-transform: uppercase; letter-spacing: .4px; }
    .insight .v { font-family: 'Space Grotesk', sans-serif; font-size: 20px; font-weight: 700; color: #191C1F; margin: 2px 0; }
    .insight .n { font-size: 13px; color: #464553; line-height: 1.4; }


    /* ---------- CHART CARDS ---------- */

    [data-testid="stPlotlyChart"] {
        background-color: #FFFFFF !important;
        border: 1px solid rgba(200, 196, 213, 0.6) !important;
        border-radius: 16px !important;
        padding: 8px !important;
        box-shadow: 0 1px 3px rgba(25, 28, 31, 0.06);
    }

    .empty-card {
        background: #FFFFFF;
        border: 1px dashed #C8C4D5;
        border-radius: 16px;
        padding: 56px 20px;
        text-align: center; color: #464553; font-size: 14px;
        min-height: 200px;
    }


    /* ---------- GENERIC CARD / SECTION ---------- */

    .card {
        background: #FFFFFF;
        border: 1px solid rgba(200, 196, 213, 0.6);
        border-radius: 16px;
        padding: 22px 24px;
        box-shadow: 0 1px 3px rgba(25, 28, 31, 0.06);
        margin-bottom: 1rem;
    }
    .card h2 {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 18px; font-weight: 600; color: #191C1F; margin: 0 0 2px 0;
    }
    .card .sub { font-size: 12px; color: #464553; margin-bottom: 12px; }
    .card ul { margin: 6px 0 0 0; padding-left: 20px; color: #464553; font-size: 14px; line-height: 1.7; }

    .section-head { margin: 1.4rem 0 0.5rem 0; }
    .section-head .t {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 20px; font-weight: 600; color: #191C1F;
        display: flex; align-items: center; gap: 8px;
    }
    .section-head .t .ms { color: #1F108E; }
    .section-head .s { font-size: 13px; color: #464553; }

    /* tables */
    .tbl-wrap { overflow-x: auto; }
    table.tbl { width: 100%; border-collapse: collapse; text-align: left; }
    table.tbl th {
        font-size: 12px; font-weight: 500; color: #464553;
        padding: 10px 14px 10px 0; border-bottom: 1px solid rgba(200, 196, 213, 0.7);
    }
    table.tbl td {
        font-size: 14px; color: #191C1F;
        padding: 12px 14px 12px 0; border-bottom: 1px solid rgba(200, 196, 213, 0.35);
    }
    table.tbl tr:last-child td { border-bottom: none; }
    table.tbl .r { text-align: right; }
    table.tbl .mono { font-family: 'Space Mono', monospace; font-size: 13px; font-variant-numeric: tabular-nums; }
    table.tbl .muted { color: #464553; }
    table.tbl .accent { color: #1F108E; }
    table.tbl .good { color: #006C49; }
    table.tbl .bad { color: #BA1A1A; }

    .code-chip {
        font-family: 'Space Mono', monospace; font-size: 13px; color: #1F108E;
        background: #F2EFFF; padding: 1px 6px; border-radius: 6px;
    }

    /* callouts */
    .callout {
        display: flex; gap: 12px; align-items: flex-start;
        border-radius: 16px; padding: 14px 16px;
        margin-bottom: 12px; font-size: 14px; color: #191C1F; line-height: 1.5;
    }
    .callout.success { background: rgba(108, 248, 187, 0.45); border: 1px solid rgba(0, 108, 73, 0.3); }
    .callout.warn    { background: rgba(255, 219, 204, 0.5);  border: 1px solid rgba(216, 119, 71, 0.3); }
    .callout.info    { background: #F2EFFF; border: 1px solid rgba(31, 16, 142, 0.2); }
    .callout.success .ms { color: #006C49; }
    .callout.warn .ms { color: #511C00; }
    .callout.info .ms { color: #1F108E; }


    /* ---------- BUTTONS ---------- */

    .stButton, .stDownloadButton { width: 100%; }

    .stButton button,
    .stDownloadButton button {
        background-color: #1F108E !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        min-height: 44px;
        width: 100%;
        transition: background-color .12s ease-out;
    }
    .stButton button p,
    .stDownloadButton button p { color: #FFFFFF !important; }

    .stButton button:hover,
    .stDownloadButton button:hover {
        background-color: #3730A3 !important;
        color: #FFFFFF !important;
    }

    /* outlined sidebar action (chat with robot) */
    [data-testid="stSidebar"] .stButton button {
        background-color: #FFFFFF !important;
        border: 1px solid rgba(31, 16, 142, 0.3) !important;
    }
    [data-testid="stSidebar"] .stButton button p { color: #1F108E !important; }
    [data-testid="stSidebar"] .stButton button:hover { background-color: #F2EFFF !important; }

    /* suggestion chips on the chat page */
    .element-container:has(.chips-marker) + div button,
    [data-testid="stElementContainer"]:has(.chips-marker) + div button {
        background-color: #FFFFFF !important;
        border: 1px solid #C8C4D5 !important;
        border-radius: 999px !important;
        min-height: 38px;
    }
    .element-container:has(.chips-marker) + div button p,
    [data-testid="stElementContainer"]:has(.chips-marker) + div button p {
        color: #1F108E !important; font-size: 13px !important;
    }
    .element-container:has(.chips-marker) + div button:hover,
    [data-testid="stElementContainer"]:has(.chips-marker) + div button:hover {
        background-color: #F2EFFF !important;
    }


    /* ---------- MISC WIDGETS ---------- */

    [data-testid="stDataFrame"] {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(200, 196, 213, 0.6);
    }

    [data-testid="stChatMessage"] {
        background: #FFFFFF;
        border: 1px solid rgba(200, 196, 213, 0.6);
        border-radius: 16px;
        padding: 14px 16px;
    }

    [data-testid="stChatInput"] { border-radius: 14px; }

    div[data-testid="stSlider"] [role="slider"] { background-color: #1F108E !important; }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 4. UI HELPERS
# ============================================================

def render(markup, target=None):
    """Send an HTML snippet to Streamlit.

    Lines are flattened first, because Streamlit's markdown parser
    treats indented lines and blank lines inside HTML as code blocks.
    """

    flat = " ".join(
        line.strip()
        for line in markup.strip().splitlines()
        if line.strip()
    )

    (target or st).markdown(
        flat,
        unsafe_allow_html=True,
    )


@st.cache_data
def robot_b64():
    """Robot avatar from app/assets/robot.png (empty string if missing)."""

    if ROBOT_PATH.exists():
        return base64.b64encode(ROBOT_PATH.read_bytes()).decode()

    return ""


def hero(pill, title, sub, badge=None, badge_tone="", show_robot=False, dot=True, icon=None):

    pill_icon = (
        f'<span class="ms" style="font-size:14px">{icon}</span>'
        if icon
        else ('<span class="dot"></span>' if dot else "")
    )

    badge_html = (
        f'<span class="hero-badge {badge_tone}">{html.escape(badge)}</span>'
        if badge
        else ""
    )

    robot = robot_b64()

    robot_html = (
        f'<img class="hero-avatar" alt="Olist AI robot" '
        f'src="data:image/png;base64,{robot}">'
        if show_robot and robot
        else ""
    )

    right = (
        f'<div class="hero-right">{badge_html}{robot_html}</div>'
        if (badge_html or robot_html)
        else ""
    )

    render(
        f"""
        <div class="hero">
            <div class="hero-left">
                <div class="hero-pill">{pill_icon}{html.escape(pill)}</div>
                <div class="hero-title">{html.escape(title)}</div>
                <div class="hero-sub">{html.escape(sub)}</div>
            </div>
            {right}
        </div>
        """
    )


def kpi_card(label, value, icon, tone="primary", chip=None, chip_tone="neutral", value_tone=""):

    chip_html = (
        f'<span class="chip chip-{chip_tone}">{html.escape(chip)}</span>'
        if chip
        else ""
    )

    return (
        '<div class="kpi">'
        '<div class="kpi-top">'
        f'<span class="kpi-label">{html.escape(label)}</span>'
        f'<div class="kpi-icon tone-{tone}"><span class="ms">{icon}</span></div>'
        "</div>"
        "<div>"
        f'<div class="kpi-value {value_tone}">{html.escape(str(value))}</div>'
        f"{chip_html}"
        "</div>"
        "</div>"
    )


def kpi_grid(cards, cols=4):

    render(
        f'<div class="kpi-grid cols-{cols}">{"".join(cards)}</div>'
    )


def insight_grid(items):
    """items: list of (tone, icon, kicker, value, note)."""

    cards = "".join(
        f'<div class="insight {tone}">'
        f'<span class="ms ic">{icon}</span>'
        "<div>"
        f'<div class="k">{html.escape(kicker)}</div>'
        f'<div class="v">{html.escape(value)}</div>'
        f'<div class="n">{html.escape(note)}</div>'
        "</div></div>"
        for tone, icon, kicker, value, note in items
    )

    render(f'<div class="insight-grid">{cards}</div>')


def callout(kind, icon, text):

    render(
        f'<div class="callout {kind}">'
        f'<span class="ms fill">{icon}</span>'
        f"<div>{text}</div></div>"
    )


def section_head(icon, title, sub=None):

    sub_html = f'<div class="s">{html.escape(sub)}</div>' if sub else ""

    render(
        '<div class="section-head">'
        f'<div class="t"><span class="ms fill">{icon}</span>{html.escape(title)}</div>'
        f"{sub_html}</div>"
    )


def html_table(headers, rows, aligns=None, classes=None):
    """Small styled table.

    headers : list of column titles
    rows    : list of lists (cell text, already plain text)
    aligns  : list of "l"/"r" per column
    classes : list of CSS classes per column (e.g. "mono muted")
    """

    aligns = aligns or ["l"] * len(headers)
    classes = classes or [""] * len(headers)

    head = "".join(
        f'<th class="{"r" if a == "r" else ""}">{html.escape(h)}</th>'
        for h, a in zip(headers, aligns)
    )

    body = ""

    for row in rows:

        cells = ""

        for value, a, cls in zip(row, aligns, classes):

            # a cell can be ("text", "extra-class") to override its tone
            if isinstance(value, tuple):
                value, extra = value
            else:
                extra = ""

            css = " ".join(
                part
                for part in [("r" if a == "r" else ""), cls, extra]
                if part
            )

            cells += f'<td class="{css}">{html.escape(str(value))}</td>'

        body += f"<tr>{cells}</tr>"

    return (
        '<div class="tbl-wrap"><table class="tbl">'
        f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody>"
        "</table></div>"
    )


def card_html(title, sub, inner):

    sub_html = f'<div class="sub">{html.escape(sub)}</div>' if sub else ""

    render(
        f'<div class="card"><h2>{html.escape(title)}</h2>{sub_html}{inner}</div>'
    )


def empty_note(text="Not enough data for this chart with the current filters."):

    render(f'<div class="empty-card">{html.escape(text)}</div>')


# ---------- Plotly helpers ----------

def style_fig(fig, title, sub=None, height=380, legend=False):

    title_html = f"<b>{title}</b>"

    if sub:
        title_html += (
            f"<br><span style='font-size:12px;color:{C['muted']};"
            f"font-weight:400'>{sub}</span>"
        )

    fig.update_layout(
        title=dict(
            text=title_html,
            x=0.02,
            xanchor="left",
            y=0.96,
            yanchor="top",
            font=dict(family=FONT_HEAD, size=18, color=C["ink"]),
        ),
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family=FONT_BODY, color=C["muted"], size=12),
        margin=dict(l=24, r=28, t=88 if sub else 66, b=28),
        showlegend=legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title=None,
        ),
        hoverlabel=dict(font_family=FONT_BODY),
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=C["outline"],
        tickfont=dict(family=FONT_MONO, size=11),
        title_font=dict(size=11),
    )

    fig.update_yaxes(
        gridcolor=C["grid"],
        zeroline=False,
        tickfont=dict(family=FONT_MONO, size=11),
        title_font=dict(size=11),
    )

    return fig


def show_chart(fig):
    """One place to render charts (change here if Streamlit renames the width option)."""

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None,
        config={"displayModeBar": False},
    )


def show_table(df, **kwargs):

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        **kwargs,
    )


def compact_number(value):

    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"

    if value >= 1_000:
        return f"{value / 1_000:.0f}K"

    return f"{value:,.0f}"


def compare_bar(labels, values, colors, title, sub, fmt, y_range=None, height=360):
    """Two-bar comparison (seller vs platform, on-time vs late)."""

    fig = go.Figure(
        go.Bar(
            x=labels,
            y=values,
            marker_color=colors,
            text=[format(v, fmt) if pd.notna(v) else "N/A" for v in values],
            textposition="outside",
            textfont=dict(family=FONT_MONO, size=13, color=C["ink"]),
            width=0.38,
            hovertemplate="%{x}: %{y:.2f}<extra></extra>",
        )
    )

    style_fig(fig, title, sub, height=height)

    if y_range:
        fig.update_yaxes(range=y_range)

    return fig


# ============================================================
# 5. DATA PATH
# Repo structure:
#
# root/
# ├── app/
# │   └── app.py
# └── data/
#     └── app_data.csv.gz
# ============================================================

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


# ============================================================
# 6. LOAD DATA
# ============================================================

@st.cache_data
def load_data():

    csv_file = DATA_DIR / "app_data.csv"
    gz_file = DATA_DIR / "app_data.csv.gz"

    if gz_file.exists():
        df = pd.read_csv(gz_file)

    elif csv_file.exists():
        df = pd.read_csv(csv_file)

    else:
        st.error(
            "Data file not found. "
            "Please put app_data.csv or app_data.csv.gz "
            "inside the data folder."
        )
        st.stop()

    required_columns = [
        "order_id",
        "order_purchase_timestamp",
        "customer_state",
        "category",
        "seller_id",
        "price",
        "is_late",
        "days_late",
        "review_score",
    ]

    missing = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing:
        st.error(
            "Missing columns: "
            + ", ".join(missing)
        )

        st.write(
            "Columns found:",
            list(df.columns)
        )

        st.stop()

    # Dates
    df["order_purchase_timestamp"] = pd.to_datetime(
        df["order_purchase_timestamp"],
        errors="coerce",
    )

    # Numeric columns
    for column in [
        "price",
        "days_late",
        "review_score",
    ]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Boolean column
    if df["is_late"].dtype == "object":

        df["is_late"] = (
            df["is_late"]
            .astype(str)
            .str.strip()
            .str.lower()
            .map(
                {
                    "true": True,
                    "false": False,
                    "1": True,
                    "0": False,
                }
            )
        )

    df["is_late"] = (
        df["is_late"]
        .fillna(False)
        .astype(bool)
    )

    df["category"] = (
        df["category"]
        .fillna("unknown")
        .astype(str)
    )

    # Month
    df["month"] = (
        df["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    return df


# ============================================================
# 7. COLLAPSE ITEM ROWS TO ONE ROW PER ORDER
# ============================================================

def make_order_table(items):

    if items.empty:
        return pd.DataFrame()

    return (
        items
        .groupby(
            "order_id",
            as_index=False,
        )
        .agg(
            order_purchase_timestamp=(
                "order_purchase_timestamp",
                "first",
            ),
            month=(
                "month",
                "first",
            ),
            customer_state=(
                "customer_state",
                "first",
            ),
            is_late=(
                "is_late",
                "first",
            ),
            days_late=(
                "days_late",
                "first",
            ),
            review_score=(
                "review_score",
                "first",
            ),
            revenue=(
                "price",
                "sum",
            ),
        )
    )


# ============================================================
# 7B. DELAY BAND
# ============================================================

def delay_band(days_late):

    if pd.isna(days_late):
        return "Unknown"

    if days_late <= 0:
        return "On time"

    elif days_late <= 7:
        return "1-7 days late"

    elif days_late <= 30:
        return "8-30 days late"

    else:
        return "30+ days late"


DELAY_ORDER = [
    "On time",
    "1-7 days late",
    "8-30 days late",
    "30+ days late",
]


# ============================================================
# 8. AI (GROQ)
# One helper sends a prompt to Groq. The key lives in Streamlit Secrets.
# ============================================================

def ask_ai(prompt):

    try:
        api_key = st.secrets["GROQ_API_KEY"]

    except Exception:
        return (
            "AI is not configured yet. "
            "Please add GROQ_API_KEY in Streamlit Secrets."
        )

    try:
        from openai import OpenAI

    except ImportError:
        return (
            "The openai package is not installed. "
            "Add openai to requirements.txt."
        )

    model_name = st.secrets.get(
        "GROQ_MODEL",
        "openai/gpt-oss-120b",
    )

    client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=api_key,
    )

    for attempt in range(2):

        try:

            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
            )

            text = response.choices[0].message.content

            if text:
                return text

            return (
                "The AI returned an empty answer. "
                "Please try again."
            )

        except Exception as e:

            error_text = str(e)

            if (
                "429" in error_text
                or "rate" in error_text.lower()
            ):
                return (
                    "The AI usage limit was reached. "
                    "Please wait a minute and try again."
                )

            is_temporary = (
                "503" in error_text
                or "overloaded" in error_text.lower()
            )

            if is_temporary and attempt == 0:
                time.sleep(2 + random.uniform(0.2, 0.8))
                continue

            return (
                "The AI is not available right now.\n\n"
                f"Technical detail: {error_text[:200]}"
            )


def ai_summary(facts):

    prompt = f"""
You are a business analyst supporting the COO of Olist,
a Brazilian e-commerce marketplace.

Use ONLY the figures below.
Do not invent any values.

Write exactly four concise bullet points in simple English:

1. Main finding
2. Main operational risk
3. Recommended action
4. Interpretation caution

Important:
Late delivery is associated with lower reviews,
but this does not prove causation.

CURRENT DASHBOARD DATA

{facts}
"""

    return ask_ai(prompt)


# ============================================================
# 8A. LOAD MAIN DATA
# ============================================================

DATA = load_data()
ALL_ORDERS = make_order_table(DATA)


# ============================================================
# 8B. ASK THE DATA (AI CHAT)
# The AI never sees raw orders. It reads small summary tables
# built from the data and must answer only from them.
# ============================================================

@st.cache_data
def chat_facts():

    data = load_data()
    orders = make_order_table(data)

    orders["delay_group"] = orders["days_late"].apply(delay_band)
    orders["ym"] = orders["month"].dt.strftime("%Y-%m")

    def rate_table(df, by):

        table = df.groupby(by).agg(
            orders=("order_id", "count"),
            late_orders=("is_late", "sum"),
            late_rate_pct=("is_late", "mean"),
            avg_review=("review_score", "mean"),
            revenue_brl=("revenue", "sum"),
        )

        table["late_rate_pct"] = (
            table["late_rate_pct"] * 100
        ).round(1)

        return table.round(2)

    by_state = rate_table(
        orders,
        "customer_state",
    ).sort_values(
        "late_rate_pct",
        ascending=False,
    )

    by_month = rate_table(
        orders[orders["month"] >= pd.Timestamp("2017-01-01")],
        "ym",
    )

    by_delay = (
        orders
        .groupby("delay_group")
        .agg(
            reviewed_orders=("review_score", "count"),
            avg_review=("review_score", "mean"),
        )
        .round(2)
        .reindex(DELAY_ORDER)
    )

    order_category = (
        data
        .groupby(["order_id", "category"], as_index=False)
        .agg(
            price=("price", "sum"),
            is_late=("is_late", "first"),
            review_score=("review_score", "first"),
        )
    )

    by_category = order_category.groupby("category").agg(
        orders=("order_id", "count"),
        revenue_brl=("price", "sum"),
        late_rate_pct=("is_late", "mean"),
        avg_review=("review_score", "mean"),
    )

    by_category["late_rate_pct"] = (
        by_category["late_rate_pct"] * 100
    ).round(1)

    by_category = (
        by_category[by_category["orders"] >= 100]
        .sort_values("revenue_brl", ascending=False)
        .round(2)
    )

    seller_orders = (
        data
        .groupby(["seller_id", "order_id"], as_index=False)
        .agg(is_late=("is_late", "first"))
    )

    by_seller = seller_orders.groupby("seller_id").agg(
        orders=("order_id", "count"),
        late_rate_pct=("is_late", "mean"),
    )

    by_seller = by_seller[by_seller["orders"] >= 30]

    by_seller["late_rate_pct"] = (
        by_seller["late_rate_pct"] * 100
    ).round(1)

    worst_sellers = (
        by_seller
        .sort_values("late_rate_pct", ascending=False)
        .head(15)
    )

    worst_sellers.index = [
        seller_id[:6]
        for seller_id in worst_sellers.index
    ]

    worst_sellers.index.name = "seller_id_start"

    return (
        f"OVERALL: {len(orders):,} delivered orders, "
        f"{int(orders['is_late'].sum()):,} late "
        f"({orders['is_late'].mean() * 100:.2f}%), "
        f"revenue {data['price'].sum():,.0f} BRL (item prices only), "
        f"average review {orders['review_score'].mean():.2f}.\n\n"
        "BY CUSTOMER STATE:\n"
        + by_state.to_csv()
        + "\nBY PURCHASE MONTH (from Jan 2017):\n"
        + by_month.to_csv()
        + "\nREVIEW BY DELAY GROUP (orders with a review):\n"
        + by_delay.to_csv()
        + "\nCATEGORIES WITH AT LEAST 100 ORDERS:\n"
        + by_category.to_csv()
        + f"\nSELLERS: {len(by_seller)} sellers have 30+ orders. "
        "The 15 highest late rates (first 6 characters of the seller ID):\n"
        + worst_sellers.to_csv()
    )


def chat_page():

    hero(
        "AI assistant",
        "Ask the data",
        "An AI assistant answers from summary tables built from our "
        "Olist data. Check important numbers against the dashboard.",
        badge="Groq · summary tables only",
        badge_tone="neutral",
        show_robot=True,
    )

    if "chat" not in st.session_state:
        st.session_state.chat = []

    suggestions = [
        "Which state has the highest late rate?",
        "How do late deliveries affect review scores?",
        "Which categories earn the most revenue?",
    ]

    render('<div class="chips-marker"></div>')

    chip_columns = st.columns(len(suggestions), gap="small")

    picked = None

    for column, text in zip(chip_columns, suggestions):

        if column.button(text, key=f"chip_{text}"):
            picked = text

    robot_avatar = (
        str(ROBOT_PATH)
        if ROBOT_PATH.exists()
        else "🤖"
    )

    for message in st.session_state.chat:

        avatar = robot_avatar if message["role"] == "assistant" else None

        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["text"])

    question = st.chat_input(
        "Ask about Olist deliveries, e.g. "
        "Which state has the highest late rate?"
    ) or picked

    if question:

        st.session_state.chat.append(
            {"role": "user", "text": question}
        )

        with st.chat_message("user"):
            st.markdown(question)

        history = "\n".join(
            f"{m['role']}: {m['text']}"
            for m in st.session_state.chat[-7:-1]
        )

        prompt = (
            "You are a data assistant for the COO of Olist, "
            "a Brazilian online marketplace. "
            "Answer ONLY from the data tables below. "
            "Use only numbers that appear in the tables. "
            "If the answer is not in the tables, say you cannot "
            "answer it from this data. "
            "Say late deliveries are 'associated with' lower reviews, "
            "never that they 'cause' them. "
            "Money is in BRL. Keep the answer under 120 words.\n\n"
            "DATA TABLES\n"
            + chat_facts()
            + "\nCONVERSATION SO FAR\n"
            + history
            + "\n\nQUESTION: "
            + question
        )

        with st.chat_message("assistant", avatar=robot_avatar):

            with st.spinner("Thinking..."):
                answer = ask_ai(prompt)

            st.markdown(answer)

        st.session_state.chat.append(
            {"role": "assistant", "text": answer}
        )

    if st.session_state.chat and st.button("Clear chat"):

        st.session_state.chat = []
        st.rerun()


@st.cache_data
def get_seller_orders():
    """One row per seller / order (cached, the groupby is heavy)."""

    return (
        load_data()
        .groupby(
            ["seller_id", "order_id"],
            as_index=False,
        )
        .agg(
            is_late=("is_late", "first"),
            review_score=("review_score", "first"),
            revenue=("price", "sum"),
            days_late=("days_late", "first"),
            purchase_date=("order_purchase_timestamp", "first"),
        )
    )


# ============================================================
# 9. SIDEBAR NAVIGATION
# ============================================================

PAGES = [
    "Dashboard",
    "Statistical Test",
    "Seller Lookup",
    "Data Cleaning",
    "Ask the data",
]

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


def open_chat_page():
    st.session_state.page = "Ask the data"


render(
    """
    <div class="brand">
        <div class="brand-mark"><span class="ms fill" style="font-size:22px">inventory_2</span></div>
        <div>
            <div class="brand-name">Olist Operations</div>
            <div class="brand-sub">Brazil E-Commerce</div>
        </div>
    </div>
    <div class="side-label">Workspace</div>
    """,
    target=st.sidebar,
)

page = st.sidebar.radio(
    "Page",
    PAGES,
    key="page",
    label_visibility="collapsed",
)

_robot = robot_b64()

_robot_img = (
    f'<img src="data:image/png;base64,{_robot}" alt="Olist AI robot">'
    if _robot
    else '<span style="font-size:34px">🤖</span>'
)

render(
    f"""
    <div class="robot-card">
        {_robot_img}
        <div>
            <div class="t">Ask the data</div>
            <div class="s"><span class="online-dot"></span>AI Robot Assistant</div>
        </div>
    </div>
    """,
    target=st.sidebar,
)

st.sidebar.button(
    "Chat with Data Robot",
    on_click=open_chat_page,
)


# ============================================================
# 10. DASHBOARD
# ============================================================

if page == "Dashboard":

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    hero(
        "Olist Operations Analytics",
        "Olist Operations Dashboard",
        "Late Deliveries, Low Stars · Delivery performance, "
        "revenue and customer experience",
        show_robot=True,
    )

    # --------------------------------------------------------
    # SIDEBAR FILTERS
    # --------------------------------------------------------

    render(
        '<div class="side-label" style="margin-top:1.2rem">Filters</div>',
        target=st.sidebar,
    )

    min_date = (
        DATA["order_purchase_timestamp"]
        .min()
        .date()
    )

    max_date = (
        DATA["order_purchase_timestamp"]
        .max()
        .date()
    )

    selected_dates = st.sidebar.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    state_options = sorted(
        DATA["customer_state"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_states = st.sidebar.multiselect(
        "State",
        state_options,
        placeholder="All states",
    )

    category_options = sorted(
        DATA["category"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_categories = st.sidebar.multiselect(
        "Product category",
        category_options,
        placeholder="All categories",
    )

    # --------------------------------------------------------
    # APPLY FILTERS
    # --------------------------------------------------------

    filtered = DATA.copy()

    if (
        isinstance(selected_dates, (list, tuple))
        and len(selected_dates) == 2
    ):

        start_date = pd.Timestamp(selected_dates[0])

        end_date = (
            pd.Timestamp(selected_dates[1])
            + pd.Timedelta(days=1)
        )

        filtered = filtered[
            (filtered["order_purchase_timestamp"] >= start_date)
            & (filtered["order_purchase_timestamp"] < end_date)
        ]

    if selected_states:

        filtered = filtered[
            filtered["customer_state"].isin(selected_states)
        ]

    if selected_categories:

        filtered = filtered[
            filtered["category"].isin(selected_categories)
        ]

    if filtered.empty:

        st.warning("No orders match the current filters.")
        st.stop()

    orders = make_order_table(filtered)

    reviewed = orders.dropna(subset=["review_score"])

    # --------------------------------------------------------
    # KPIs
    # --------------------------------------------------------

    total_orders = len(orders)

    total_revenue = filtered["price"].sum()

    late_rate = orders["is_late"].mean() * 100

    on_time_rate = 100 - late_rate

    avg_review = reviewed["review_score"].mean()

    platform_late_rate = ALL_ORDERS["is_late"].mean() * 100

    late_vs_platform = late_rate - platform_late_rate

    ontime_review = reviewed[~reviewed["is_late"]]["review_score"].mean()
    late_review = reviewed[reviewed["is_late"]]["review_score"].mean()

    if abs(late_vs_platform) < 0.05:
        late_chip = f"{late_rate:.1f}% late"
        late_chip_tone = "neutral"

    else:
        late_chip = (
            f"{late_rate:.1f}% late · "
            f"{late_vs_platform:+.1f} pts vs all orders"
        )
        late_chip_tone = "good" if late_vs_platform < 0 else "bad"

    kpi_grid(
        [
            kpi_card(
                "Orders",
                f"{total_orders:,}",
                "shopping_bag",
                chip=f"{total_orders / len(ALL_ORDERS) * 100:.1f}% of all orders",
                chip_tone="primary",
            ),
            kpi_card(
                "Revenue",
                f"{total_revenue / 1_000_000:.1f}M BRL",
                "payments",
                chip=f"{total_revenue / total_orders:,.1f} BRL / order",
            ),
            kpi_card(
                "On-time rate",
                f"{on_time_rate:.1f}%",
                "local_shipping",
                tone="good",
                chip=late_chip,
                chip_tone=late_chip_tone,
            ),
            kpi_card(
                "Avg review",
                f"{avg_review:.2f}" if pd.notna(avg_review) else "N/A",
                "star",
                tone="warn",
                chip=(
                    f"{ontime_review:.2f} on-time avg"
                    if pd.notna(ontime_review)
                    else None
                ),
            ),
        ]
    )

    # --------------------------------------------------------
    # MONTHLY TREND
    # --------------------------------------------------------

    monthly = (
        orders
        .groupby("month", as_index=False)
        .agg(
            orders=("order_id", "count"),
            revenue=("revenue", "sum"),
            late_rate=("is_late", "mean"),
        )
        .sort_values("month")
    )

    # 2016 is almost empty
    monthly = monthly[
        monthly["month"] >= pd.Timestamp("2017-01-01")
    ].copy()

    monthly["3-month average"] = (
        monthly["orders"].rolling(3).mean()
    )

    monthly["late_rate"] = monthly["late_rate"] * 100

    # --------------------------------------------------------
    # STATE SUMMARY
    # --------------------------------------------------------

    state_summary = (
        orders
        .groupby("customer_state", as_index=False)
        .agg(
            orders=("order_id", "count"),
            late_orders=("is_late", "sum"),
            late_rate=("is_late", "mean"),
        )
    )

    state_summary["late_rate"] *= 100

    state_chart = (
        state_summary[state_summary["orders"] >= 100]
        .sort_values("late_rate", ascending=False)
        .head(10)
    )

    # --------------------------------------------------------
    # REVIEW BY DELAY
    # --------------------------------------------------------

    review_delay = reviewed.copy()

    review_delay["delay_group"] = (
        review_delay["days_late"].apply(delay_band)
    )

    review_summary = (
        review_delay
        .groupby("delay_group", as_index=False)
        .agg(
            average_review=("review_score", "mean"),
            orders=("order_id", "count"),
        )
    )

    review_summary["delay_group"] = pd.Categorical(
        review_summary["delay_group"],
        categories=DELAY_ORDER,
        ordered=True,
    )

    review_summary = review_summary.sort_values("delay_group")

    # --------------------------------------------------------
    # CATEGORY SUMMARY
    # --------------------------------------------------------

    category_summary = (
        filtered
        .groupby("category", as_index=False)["price"]
        .sum()
        .sort_values("price", ascending=False)
        .head(10)
    )

    # --------------------------------------------------------
    # INSIGHT STRIP (all numbers come from the filtered data)
    # --------------------------------------------------------

    insights = []

    if not state_chart.empty:

        worst = state_chart.iloc[0]

        insights.append(
            (
                "bad",
                "warning",
                "Highest late rate",
                f"{worst['customer_state']} · {worst['late_rate']:.1f}%",
                f"{int(worst['late_orders']):,} late of "
                f"{int(worst['orders']):,} orders "
                f"(states with 100+ orders).",
            )
        )

    if not monthly.empty:

        peak = monthly.loc[monthly["orders"].idxmax()]

        insights.append(
            (
                "primary",
                "trending_up",
                "Peak month",
                f"{peak['month'].strftime('%b %Y')} · {int(peak['orders']):,}",
                f"Highest order volume; revenue that month "
                f"{peak['revenue'] / 1_000:,.0f}K BRL.",
            )
        )

    if pd.notna(ontime_review) and pd.notna(late_review):

        insights.append(
            (
                "warn",
                "star_half",
                "Review gap when late",
                f"{ontime_review - late_review:.2f} stars lower",
                f"On-time {ontime_review:.2f} vs late {late_review:.2f}. "
                "An association, not proof of cause.",
            )
        )

    if insights:
        insight_grid(insights)

    # ========================================================
    # CHART ROW 1  (7 / 5)
    # ========================================================

    left, right = st.columns([7, 5], gap="medium")

    with left:

        if monthly.empty:
            empty_note()

        else:

            fig_month = go.Figure()

            fig_month.add_trace(
                go.Scatter(
                    x=monthly["month"],
                    y=monthly["orders"],
                    name="Orders",
                    mode="lines+markers",
                    line=dict(color=C["primary"], width=3),
                    marker=dict(size=6),
                    fill="tozeroy",
                    fillcolor="rgba(31,16,142,0.06)",
                    hovertemplate="%{x|%b %Y}: %{y:,} orders<extra></extra>",
                )
            )

            fig_month.add_trace(
                go.Scatter(
                    x=monthly["month"],
                    y=monthly["3-month average"],
                    name="3-month avg",
                    mode="lines",
                    line=dict(color=C["green"], width=3),
                    hovertemplate="%{x|%b %Y}: %{y:,.0f} avg<extra></extra>",
                )
            )

            peak_row = monthly.loc[monthly["orders"].idxmax()]

            fig_month.add_annotation(
                x=peak_row["month"],
                y=peak_row["orders"],
                text=(
                    f"{peak_row['month'].strftime('%b %y')}: "
                    f"{int(peak_row['orders']):,}"
                ),
                showarrow=True,
                arrowhead=0,
                arrowcolor=C["ink"],
                ax=0,
                ay=-34,
                bgcolor=C["ink"],
                font=dict(color="#FFFFFF", size=11, family=FONT_MONO),
                borderpad=5,
            )

            style_fig(
                fig_month,
                "Monthly trend",
                "Order volume vs 3-month rolling average",
                height=400,
                legend=True,
            )

            show_chart(fig_month)

    with right:

        if state_chart.empty:
            empty_note("No state has 100+ orders under the current filters.")

        else:

            state_plot = state_chart.copy().reset_index(drop=True)

            # Rank decides the colour: top 2 red, next 3 orange, rest indigo
            state_plot["tier"] = [
                "Highest 2" if i < 2 else "Elevated" if i < 5 else "Other"
                for i in range(len(state_plot))
            ]

            state_plot = state_plot.sort_values("late_rate")

            fig_state = px.bar(
                state_plot,
                x="late_rate",
                y="customer_state",
                orientation="h",
                text="late_rate",
                color="tier",
                color_discrete_map={
                    "Highest 2": C["red"],
                    "Elevated": C["orange"],
                    "Other": C["primary"],
                },
                labels={
                    "late_rate": "Late delivery rate (%)",
                    "customer_state": "",
                },
            )

            fig_state.update_yaxes(
                categoryorder="array",
                categoryarray=list(state_plot["customer_state"]),
            )

            fig_state.update_traces(
                texttemplate="%{text:.1f}%",
                textposition="outside",
                cliponaxis=False,
            )

            style_fig(
                fig_state,
                "Late rate by state",
                "Top 10 states by late delivery (%)",
                height=400,
            )

            fig_state.update_xaxes(range=[0, state_plot["late_rate"].max() * 1.18])

            show_chart(fig_state)

    # ========================================================
    # CHART ROW 2  (5 / 7)
    # ========================================================

    left, right = st.columns([5, 7], gap="medium")

    with left:

        if review_summary.empty:
            empty_note("No reviews under the current filters.")

        else:

            fig_review = px.bar(
                review_summary,
                x="delay_group",
                y="average_review",
                text="average_review",
                color="delay_group",
                category_orders={"delay_group": DELAY_ORDER},
                color_discrete_map=DELAY_COLORS,
                labels={
                    "delay_group": "",
                    "average_review": "Average review",
                },
                hover_data={"orders": ":,"},
            )

            fig_review.update_traces(
                texttemplate="%{text:.2f}",
                textposition="outside",
                width=0.5,
                textfont=dict(family=FONT_MONO, size=13, color=C["ink"]),
            )

            style_fig(
                fig_review,
                "Review by delay",
                "Average customer rating (1-5 stars) by delivery timeliness",
                height=400,
            )

            fig_review.update_yaxes(range=[0, 5.4])

            show_chart(fig_review)

    with right:

        category_plot = category_summary.sort_values("price")

        fig_category = go.Figure(
            go.Bar(
                x=category_plot["price"],
                y=category_plot["category"],
                orientation="h",
                marker_color=C["primary"],
                text=[compact_number(v) for v in category_plot["price"]],
                textposition="outside",
                textfont=dict(family=FONT_MONO, size=12, color=C["ink"]),
                cliponaxis=False,
                hovertemplate="%{y}: %{x:,.0f} BRL<extra></extra>",
            )
        )

        style_fig(
            fig_category,
            "Top categories",
            "Highest revenue product categories (BRL)",
            height=400,
        )

        fig_category.update_xaxes(range=[0, category_plot["price"].max() * 1.18])

        show_chart(fig_category)

    # ========================================================
    # CHART ROW 3  (7 / 5)  - late-rate trend + delay severity
    # ========================================================

    left, right = st.columns([7, 5], gap="medium")

    with left:

        if monthly.empty:
            empty_note()

        else:

            fig_late_trend = go.Figure()

            fig_late_trend.add_trace(
                go.Scatter(
                    x=monthly["month"],
                    y=monthly["late_rate"],
                    name="Late rate",
                    mode="lines+markers",
                    line=dict(color=C["red"], width=3),
                    marker=dict(size=6),
                    fill="tozeroy",
                    fillcolor="rgba(186,26,26,0.07)",
                    hovertemplate="%{x|%b %Y}: %{y:.1f}% late<extra></extra>",
                )
            )

            fig_late_trend.add_hline(
                y=late_rate,
                line_dash="dash",
                line_color=C["muted"],
                annotation_text=f"Period average {late_rate:.1f}%",
                annotation_position="top left",
                annotation_font=dict(size=11, family=FONT_MONO, color=C["muted"]),
            )

            style_fig(
                fig_late_trend,
                "Late rate over time",
                "Share of orders delivered after the estimated date (%)",
                height=380,
            )

            fig_late_trend.update_yaxes(
                ticksuffix="%",
                rangemode="tozero",
            )

            show_chart(fig_late_trend)

    with right:

        severity = orders["days_late"].apply(delay_band)

        severity = (
            severity[severity != "Unknown"]
            .value_counts()
            .reindex(DELAY_ORDER)
            .dropna()
            .reset_index()
        )

        severity.columns = ["delay_group", "orders"]

        fig_severity = px.pie(
            severity,
            names="delay_group",
            values="orders",
            hole=0.62,
            color="delay_group",
            color_discrete_map=DELAY_COLORS,
            category_orders={"delay_group": DELAY_ORDER},
        )

        fig_severity.update_traces(
            sort=False,
            textinfo="percent",
            textfont=dict(family=FONT_MONO, size=12),
            hovertemplate="%{label}: %{value:,} orders<extra></extra>",
            marker=dict(line=dict(color="#FFFFFF", width=2)),
        )

        style_fig(
            fig_severity,
            "Delivery punctuality mix",
            "Share of orders by how late they arrived",
            height=380,
            legend=True,
        )

        fig_severity.update_layout(
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.02,
                xanchor="center",
                x=0.5,
            ),
            annotations=[
                dict(
                    text=f"<b>{late_rate:.1f}%</b><br>late",
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(family=FONT_HEAD, size=20, color=C["ink"]),
                )
            ],
        )

        show_chart(fig_severity)

    # ========================================================
    # AI ANALYSIS
    # ========================================================

    section_head(
        "auto_awesome",
        "AI analysis",
        "Only aggregate figures are sent to the AI model; "
        "raw order-level data is not sent.",
    )

    button_column, _spacer = st.columns([1, 3])

    run_ai = button_column.button("Explain current results with AI")

    if run_ai:

        top_states = (
            state_summary
            .sort_values("late_rate", ascending=False)
            .head(3)
        )

        facts = [
            f"Orders: {total_orders:,}",
            f"Revenue: {total_revenue:,.0f} BRL",
            f"On-time rate: {on_time_rate:.1f}%",
            f"Late rate: {late_rate:.1f}%",
        ]

        if pd.notna(avg_review):
            facts.append(f"Average review: {avg_review:.2f}")

        if not top_states.empty:

            top_state_text = ", ".join(
                f"{row.customer_state}: {row.late_rate:.1f}%"
                for row in top_states.itertuples()
            )

            facts.append(
                "Highest late-rate states: " + top_state_text
            )

        with st.spinner("The AI is analysing the current results..."):
            result = ai_summary("\n".join(facts))

        st.markdown(result)

        st.caption(
            "AI-generated interpretation. "
            "Always verify it against the charts "
            "before using it in the report."
        )

    # ========================================================
    # CSV DOWNLOAD
    # ========================================================

    st.sidebar.divider()

    csv_data = (
        filtered
        .drop(columns=["month"], errors="ignore")
        .to_csv(index=False)
        .encode("utf-8")
    )

    st.sidebar.download_button(
        "Download CSV",
        data=csv_data,
        file_name="olist_filtered_data.csv",
        mime="text/csv",
    )


# ============================================================
# 11. STATISTICAL TEST
# ============================================================

elif page == "Statistical Test":

    review_data = ALL_ORDERS.dropna(subset=["review_score"])

    late_scores = review_data[review_data["is_late"]]["review_score"]

    ontime_scores = review_data[~review_data["is_late"]]["review_score"]

    late_mean = late_scores.mean()
    ontime_mean = ontime_scores.mean()

    gap = ontime_mean - late_mean

    t_stat, p_value = stats.ttest_ind(
        late_scores,
        ontime_scores,
        equal_var=False,
        nan_policy="omit",
    )

    # 95% confidence interval for the gap (Welch standard error)
    n_late = len(late_scores)
    n_ontime = len(ontime_scores)

    standard_error = (
        late_scores.var(ddof=1) / n_late
        + ontime_scores.var(ddof=1) / n_ontime
    ) ** 0.5

    ci_low = gap - 1.96 * standard_error
    ci_high = gap + 1.96 * standard_error

    # Cohen's d (effect size)
    pooled_sd = (
        (
            (n_late - 1) * late_scores.var(ddof=1)
            + (n_ontime - 1) * ontime_scores.var(ddof=1)
        )
        / (n_late + n_ontime - 2)
    ) ** 0.5

    cohen_d = (late_mean - ontime_mean) / pooled_sd

    size_label = (
        "small" if abs(cohen_d) < 0.5
        else "medium" if abs(cohen_d) < 0.8
        else "large"
    )

    p_text = "< 0.001" if p_value < 0.001 else f"{p_value:.4f}"

    significant = p_value < 0.05

    hero(
        "Welch two-sample t-test",
        "Statistical Test",
        "Do late deliveries receive significantly lower customer reviews?",
        badge=(
            f"p {p_text} · Significant"
            if significant
            else f"p = {p_text} · Not significant"
        ),
        badge_tone="" if significant else "warn",
        icon="science",
        dot=False,
    )

    kpi_grid(
        [
            kpi_card(
                "On-time review",
                f"{ontime_mean:.2f}",
                "verified",
                tone="good",
                chip=f"{n_ontime:,} reviewed orders",
            ),
            kpi_card(
                "Late review",
                f"{late_mean:.2f}",
                "schedule",
                tone="bad",
                chip=f"{n_late:,} reviewed orders",
                value_tone="bad",
            ),
            kpi_card(
                "Review gap",
                f"{gap:.2f} stars",
                "trending_down",
                tone="primary",
                chip="On-time minus late",
                value_tone="primary",
            ),
        ],
        cols=3,
    )

    left, right = st.columns(2, gap="medium")

    with left:

        card_html(
            "Welch t-test summary",
            "Comparing customer review scores across delivery groups",
            html_table(
                ["Measure", "Result"],
                [
                    ["On-time orders with review", f"{n_ontime:,}"],
                    ["Late orders with review", f"{n_late:,}"],
                    ["Gap (on-time minus late)", f"{gap:.2f} stars"],
                    [
                        "95% confidence interval",
                        f"{ci_low:.2f} to {ci_high:.2f}",
                    ],
                    ["Welch t-statistic", (f"{t_stat:.2f}", "accent")],
                    ["p-value", (p_text, "good" if significant else "bad")],
                    [
                        "Effect size (Cohen's d)",
                        f"{cohen_d:.2f} ({size_label})",
                    ],
                ],
                aligns=["l", "r"],
                classes=["", "mono"],
            ),
        )

        if significant:

            callout(
                "success",
                "check_circle",
                "Late deliveries are associated with "
                "significantly lower customer review scores "
                f"(Welch t-test, p {p_text}).",
            )

        else:

            callout(
                "warn",
                "help",
                "The difference in review scores is not statistically "
                "significant at the 5% level.",
            )

        callout(
            "warn",
            "info",
            "Association does not prove causation. "
            "Other factors such as product quality or carrier distance "
            "may also affect review scores.",
        )

    with right:

        fig_test = compare_bar(
            ["On time", "Late"],
            [ontime_mean, late_mean],
            [C["green"], C["red"]],
            "Average review: on-time vs late",
            "Mean star rating (1 to 5 scale)",
            ".2f",
            y_range=[0, 5.4],
            height=520,
        )

        show_chart(fig_test)

    # ---------- star distribution ----------

    left, right = st.columns([7, 5], gap="medium")

    with left:

        star_mix = pd.DataFrame(
            {
                "Stars": [1, 2, 3, 4, 5],
                "On time": [
                    (ontime_scores == s).mean() * 100
                    for s in [1, 2, 3, 4, 5]
                ],
                "Late": [
                    (late_scores == s).mean() * 100
                    for s in [1, 2, 3, 4, 5]
                ],
            }
        )

        fig_stars = go.Figure()

        fig_stars.add_trace(
            go.Bar(
                x=star_mix["Stars"],
                y=star_mix["On time"],
                name="On time",
                marker_color=C["green"],
                hovertemplate="%{x} stars: %{y:.1f}%<extra>On time</extra>",
            )
        )

        fig_stars.add_trace(
            go.Bar(
                x=star_mix["Stars"],
                y=star_mix["Late"],
                name="Late",
                marker_color=C["red"],
                hovertemplate="%{x} stars: %{y:.1f}%<extra>Late</extra>",
            )
        )

        style_fig(
            fig_stars,
            "Star rating distribution",
            "Share of reviewed orders giving each rating (%)",
            height=380,
            legend=True,
        )

        fig_stars.update_layout(barmode="group")

        fig_stars.update_xaxes(
            tickvals=[1, 2, 3, 4, 5],
            ticktext=["1 ★", "2 ★", "3 ★", "4 ★", "5 ★"],
        )

        fig_stars.update_yaxes(ticksuffix="%")

        show_chart(fig_stars)

    with right:

        card_html(
            "How to read this test",
            "A plain-language summary",
            "<ul>"
            "<li><b>Null hypothesis:</b> late and on-time orders have "
            "the same average review.</li>"
            "<li><b>Welch test:</b> compares two means without assuming "
            "equal variances.</li>"
            f"<li><b>Effect size:</b> d = {cohen_d:.2f} is a "
            f"{size_label} difference.</li>"
            "<li><b>Caution:</b> the test shows an association only.</li>"
            "</ul>",
        )


# ============================================================
# 12. SELLER LOOKUP
# ============================================================

elif page == "Seller Lookup":

    hero_slot = st.empty()

    seller_orders = get_seller_orders()

    seller_counts = (
        seller_orders
        .groupby("seller_id")["order_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    with st.container():

        control_left, control_right = st.columns([5, 7], gap="large")

        with control_left:

            min_orders = st.slider(
                "Minimum seller orders",
                min_value=1,
                max_value=100,
                value=30,
            )

        eligible_sellers = (
            seller_counts[seller_counts >= min_orders]
            .index
            .tolist()
        )

        if not eligible_sellers:

            with hero_slot.container():

                hero(
                    "Seller performance",
                    "Seller Lookup",
                    "Compare one seller's delivery and review performance "
                    "with the overall platform.",
                    icon="storefront",
                    dot=False,
                )

            st.warning("No seller meets this minimum order threshold.")
            st.stop()

        with control_right:

            selected_seller = st.selectbox(
                "Select seller",
                eligible_sellers,
                format_func=lambda seller_id: (
                    f"{seller_id[:10]}... "
                    f"({seller_counts[seller_id]:,} orders)"
                ),
            )

    with hero_slot.container():

        hero(
            "Seller performance",
            "Seller Lookup",
            "Compare one seller's delivery and review performance "
            "with the overall platform.",
            badge=f"Seller ID: {selected_seller[:8]}",
            badge_tone="neutral",
            icon="storefront",
            dot=False,
        )

    seller = seller_orders[seller_orders["seller_id"] == selected_seller]

    seller_total = len(seller)

    seller_revenue = seller["revenue"].sum()

    seller_late_rate = seller["is_late"].mean() * 100

    seller_review = seller["review_score"].mean()

    platform_late_rate = ALL_ORDERS["is_late"].mean() * 100

    platform_review = ALL_ORDERS["review_score"].mean()

    late_delta = seller_late_rate - platform_late_rate

    late_better = late_delta <= 0

    if pd.notna(seller_review):

        review_delta = seller_review - platform_review

        review_chip = f"{review_delta:+.2f} vs platform"

        review_tone = "good" if review_delta >= 0 else "bad"

    else:

        review_chip = None
        review_tone = "neutral"

    kpi_grid(
        [
            kpi_card(
                "Orders",
                f"{seller_total:,}",
                "shopping_bag",
                chip=f"{seller_total / len(ALL_ORDERS) * 100:.2f}% of platform orders",
                chip_tone="primary",
            ),
            kpi_card(
                "Revenue",
                f"{seller_revenue:,.0f} BRL",
                "payments",
                chip=f"{seller_revenue / seller_total:,.1f} BRL / order",
            ),
            kpi_card(
                "Late rate",
                f"{seller_late_rate:.1f}%",
                "local_shipping",
                tone="good" if late_better else "bad",
                chip=f"{late_delta:+.1f} pts vs platform",
                chip_tone="good" if late_better else "bad",
            ),
            kpi_card(
                "Avg review",
                f"{seller_review:.2f}" if pd.notna(seller_review) else "N/A",
                "star",
                tone="warn",
                chip=review_chip,
                chip_tone=review_tone,
            ),
        ]
    )

    left, right = st.columns(2, gap="medium")

    with left:

        fig_late = compare_bar(
            ["Seller", "Platform"],
            [seller_late_rate, platform_late_rate],
            [C["green"] if late_better else C["orange"], C["primary"]],
            "Late rate comparison",
            "Seller vs platform average (%)",
            ".1f",
            height=360,
        )

        fig_late.update_traces(
            texttemplate="%{y:.1f}%",
            hovertemplate="%{x}: %{y:.1f}%<extra></extra>",
        )

        fig_late.update_yaxes(
            rangemode="tozero",
            range=[0, max(seller_late_rate, platform_late_rate) * 1.25 + 1],
        )

        show_chart(fig_late)

    with right:

        seller_better_review = (
            pd.notna(seller_review) and seller_review >= platform_review
        )

        fig_seller_review = compare_bar(
            ["Seller", "Platform"],
            [seller_review, platform_review],
            [
                C["green"] if seller_better_review else C["orange"],
                C["primary"],
            ],
            "Review score comparison",
            "Average customer rating (1-5 stars)",
            ".2f",
            y_range=[0, 5.4],
            height=360,
        )

        show_chart(fig_seller_review)

    late_seller_orders = (
        seller[seller["is_late"]]
        .sort_values("days_late", ascending=False)
    )

    section_head(
        "schedule",
        "Late orders for this seller",
        "Sorted by longest delivery delay",
    )

    if late_seller_orders.empty:

        callout(
            "success",
            "check_circle",
            "This seller has no late orders.",
        )

    else:

        show_table(
            late_seller_orders[
                [
                    "order_id",
                    "purchase_date",
                    "days_late",
                    "review_score",
                    "revenue",
                ]
            ],
            column_config={
                "order_id": st.column_config.TextColumn("Order ID"),
                "purchase_date": st.column_config.DatetimeColumn(
                    "Purchase date",
                    format="YYYY-MM-DD HH:mm",
                ),
                "days_late": st.column_config.NumberColumn(
                    "Days late",
                    format="%.1f",
                ),
                "review_score": st.column_config.NumberColumn(
                    "Review",
                    format="%.0f",
                ),
                "revenue": st.column_config.NumberColumn(
                    "Revenue (BRL)",
                    format="%.2f",
                ),
            },
        )


# ============================================================
# 13. DATA CLEANING
# ============================================================

elif page == "Data Cleaning":

    RAW_ORDERS = 99441

    retention = len(ALL_ORDERS) / RAW_ORDERS * 100

    hero(
        "Pipeline audit trail",
        "Data Cleaning",
        "Cleaning and preparation steps used for the Olist analysis.",
        badge=f"{retention:.1f}% retention",
        icon="cleaning_services",
        dot=False,
    )

    kpi_grid(
        [
            kpi_card(
                "Raw orders",
                f"{RAW_ORDERS:,}",
                "inventory",
                chip="Before cleaning",
            ),
            kpi_card(
                "Delivered orders analysed",
                f"{len(ALL_ORDERS):,}",
                "task_alt",
                tone="good",
                chip=f"{retention:.1f}% of raw orders kept",
                chip_tone="good",
                value_tone="primary",
            ),
            kpi_card(
                "Late orders",
                f"{int(ALL_ORDERS['is_late'].sum()):,}",
                "schedule",
                tone="bad",
                chip=f"{ALL_ORDERS['is_late'].mean() * 100:.1f}% of analysed orders",
                value_tone="bad",
            ),
        ],
        cols=3,
    )

    cleaning_steps = [
        ["01", "Convert date columns", "Dates are needed for delivery calculations", "99,441", "99,441"],
        ["02", "Keep delivered orders", "Only delivered orders can be late", "99,441", "96,478"],
        ["03", "Remove missing delivery dates", "Cannot calculate delivery performance", "96,478", "96,470"],
        ["04", "Aggregate item prices per order", "Prevent duplicated revenue", "96,470", "96,470"],
        ["05", "Check extreme delays", "Valid extreme observations are retained", "96,470", "96,470"],
        ["06", "Start monthly trend in Jan 2017", "2016 contains almost no orders", "24 months", "20 months"],
        ["07", "Keep one review per order", "Prevent duplicated review scores", "99,224", "98,673"],
        ["08", "Fill missing category names", "Avoid missing product categories", "1,559 missing", ("0 missing", "good")],
    ]

    card_html(
        "Cleaning log",
        "8-step transformation pipeline from raw CSVs to analytics-ready dataset",
        html_table(
            ["Step", "Action", "Reason", "Before", "After"],
            cleaning_steps,
            aligns=["l", "l", "l", "r", "r"],
            classes=["mono accent", "", "muted", "mono muted", "mono"],
        ),
    )

    left, right = st.columns(2, gap="medium")

    with left:

        card_html(
            "Definition of a late order",
            None,
            '<div class="callout info" style="margin-top:8px">'
            '<span class="ms">info</span>'
            "<div>An order is late when "
            '<span class="code-chip">days_late &gt; 0</span>, '
            "meaning that it arrived after Olist's estimated delivery date."
            "</div></div>",
        )

    with right:

        card_html(
            "Important data decisions",
            None,
            "<ul>"
            "<li>One order may contain several products.</li>"
            "<li>Order-level KPIs are calculated after collapsing item rows to one order.</li>"
            "<li>Revenue is the sum of item prices and excludes freight.</li>"
            "<li>Extreme delivery delays are kept because they are valid observations.</li>"
            "<li>Orders without reviews remain in delivery analysis.</li>"
            "<li>Missing reviews are excluded only from review-score calculations.</li>"
            "</ul>",
        )


# ============================================================
# 14. ASK THE DATA
# ============================================================

elif page == "Ask the data":

    chat_page()


# ============================================================
# 15. FOOTER
# ============================================================

st.divider()

st.caption(
    "Team 2 · Pandas Pioneers · "
    "Programming for Business Analytics · "
    "Olist Brazilian E-commerce Dataset"
)
