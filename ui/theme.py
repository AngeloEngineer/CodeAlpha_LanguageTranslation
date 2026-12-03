"""
Neo-Brutalist Technical Blueprint Theme & Geometric SVG Iconography.
Inspired by the user's reference architecture dashboard (#DCE9F9, #0F52CC, #FFFFFF, #111827).
Zero emojis — pure geometric line-art SVG icons and monospace module tags.
"""

import streamlit as st

# --- GEOMETRIC LINE-ART SVG ICONS (1.75px stroke, currentColor) ---
SVG_ICONS = {
    "globe": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/>'
        '<path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>'
    ),
    "code": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>'
    ),
    "database": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/>'
        '<path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>'
    ),
    "volume": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/>'
        '<path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>'
    ),
    "layers": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/>'
        '<polyline points="2 12 12 17 22 12"/></svg>'
    ),
    "file_text": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
        '<polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/>'
        '<line x1="16" y1="17" x2="8" y2="17"/></svg>'
    ),
    "shield": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>'
    ),
    "check": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="20 6 9 17 4 12"/></svg>'
    ),
}


def obtenir_icone_svg(nom: str) -> str:
    """Returns the inline SVG markup for a named geometric icon."""
    return SVG_ICONS.get(nom, SVG_ICONS["globe"])


def injecter_theme_css() -> None:
    """Injects the Neo-Brutalist Technical Blueprint CSS stylesheet."""
    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

    :root {
        --bg-blueprint: #DCE9F9;
        --bg-surface: #FFFFFF;
        --blue-cobalt: #0F52CC;
        --ink-black: #111827;
        --slate-muted: #475569;
        --pill-mint-bg: #DDF7E8;
        --pill-mint-border: #15803D;
        --pill-amber-bg: #F4C563;
        --pill-amber-border: #92400E;
    }

    /* Core background and typography */
    .stApp {
        background-color: var(--bg-blueprint) !important;
        color: var(--ink-black) !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    h1, h2, h3, .blueprint-heading {
        font-family: 'Inter', sans-serif !important;
        font-weight: 800 !important;
        color: var(--ink-black) !important;
        letter-spacing: -0.02em !important;
    }

    /* Top section banner matching the screenshot's "[01] APPLIED ENGINEERING" header */
    .section-eyebrow {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        margin-bottom: 0.35rem;
    }

    .module-index-badge {
        background-color: var(--blue-cobalt);
        color: #FFFFFF;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 3px 8px;
        border: 1.5px solid var(--ink-black);
        display: inline-block;
    }

    .module-eyebrow-text {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        font-weight: 700;
        color: var(--blue-cobalt);
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }

    /* Neo-brutalist card with hard black offset shadow */
    .bp-card {
        background-color: var(--bg-surface);
        border: 2px solid var(--ink-black);
        box-shadow: 4px 4px 0px var(--ink-black);
        padding: 1.15rem 1.25rem;
        margin: 0.85rem 0;
        color: var(--ink-black);
    }

    .bp-card-active {
        background-color: var(--bg-surface);
        border: 2.5px solid var(--blue-cobalt);
        box-shadow: 4px 4px 0px var(--blue-cobalt);
        padding: 1.15rem 1.25rem;
        margin: 0.85rem 0;
        color: var(--ink-black);
    }

    .bp-card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.75rem;
    }

    .bp-index-text {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        font-weight: 700;
        color: var(--blue-cobalt);
    }

    /* Status pills exactly like "LIVRÉ · DWH", "LIVRÉ · MÉDAILLE", "LIVRÉ · HA" */
    .bp-pill-blue {
        background-color: var(--blue-cobalt);
        color: #FFFFFF;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        font-weight: 700;
        padding: 2px 8px;
        border: 1.5px solid var(--ink-black);
        text-transform: uppercase;
    }

    .bp-pill-mint {
        background-color: var(--pill-mint-bg);
        color: var(--ink-black);
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        font-weight: 700;
        padding: 2px 8px;
        border: 1.5px solid var(--ink-black);
        text-transform: uppercase;
    }

    .bp-pill-amber {
        background-color: var(--pill-amber-bg);
        color: var(--ink-black);
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        font-weight: 700;
        padding: 2px 8px;
        border: 1.5px solid var(--ink-black);
        text-transform: uppercase;
    }

    /* Framed square SVG icon box matching the screenshot cards */
    .bp-icon-box {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 34px;
        height: 34px;
        border: 1.5px solid var(--blue-cobalt);
        color: var(--blue-cobalt);
        background-color: #F8FAFC;
        margin-bottom: 0.55rem;
    }

    /* Companion Kobo bar in technical blueprint style */
    .avatar-container {
        display: flex;
        align-items: center;
        gap: 1rem;
        background-color: var(--bg-surface);
        border: 2px solid var(--ink-black);
        box-shadow: 4px 4px 0px var(--ink-black);
        padding: 0.75rem 1rem;
        margin-bottom: 1.1rem;
    }

    .avatar-sprite {
        width: 64px;
        height: 64px;
        image-rendering: pixelated;
        image-rendering: crisp-edges;
        flex-shrink: 0;
        border: 1.5px solid var(--ink-black);
        background-color: var(--bg-blueprint);
        padding: 3px;
    }

    .avatar-bubble {
        font-size: 0.92rem;
        line-height: 1.45;
        color: var(--ink-black);
    }

    /* Form widgets and buttons in neo-brutalist style */
    .stTextArea textarea, .stTextInput input, .stSelectbox > div > div {
        background-color: #FFFFFF !important;
        color: var(--ink-black) !important;
        border: 1.8px solid var(--ink-black) !important;
        border-radius: 0px !important;
        font-family: 'Inter', sans-serif !important;
    }

    .stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
        min-height: 42px;
        border-radius: 0px !important;
        border: 2px solid var(--ink-black) !important;
        box-shadow: 3px 3px 0px var(--ink-black) !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.82rem !important;
        font-weight: 700 !important;
        transition: all 0.1s ease;
    }

    .stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {
        transform: translate(-1px, -1px);
        box-shadow: 4px 4px 0px var(--ink-black) !important;
    }

    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        border-bottom: 2px solid var(--ink-black);
        padding-bottom: 0.4rem;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #FFFFFF;
        border: 2px solid var(--ink-black);
        box-shadow: 2px 2px 0px var(--ink-black);
        padding: 0.4rem 0.9rem;
        font-family: 'JetBrains Mono', monospace;
        font-weight: 700;
        font-size: 0.8rem;
        color: var(--ink-black);
    }

    .stTabs [aria-selected="true"] {
        background-color: var(--blue-cobalt) !important;
        color: #FFFFFF !important;
    }

    /* Grid specs table inside Comprehension tab */
    .bp-spec-row {
        border-top: 1px dashed #CBD5E1;
        padding: 0.55rem 0;
        display: flex;
        flex-direction: column;
        gap: 0.15rem;
    }

    .bp-spec-label {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 700;
        color: var(--blue-cobalt);
        text-transform: uppercase;
    }

    .bp-spec-value {
        font-size: 0.95rem;
        color: var(--ink-black);
    }

    /* Mobile responsive 375px */
    @media (max-width: 600px) {
        .block-container {
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
            padding-top: 1rem !important;
        }
        .avatar-sprite {
            width: 52px;
            height: 52px;
        }
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
