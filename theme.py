"""
theme.py
--------
Shared visual language for the dashboard:
  - global CSS injection (flat colors, no gradients, sans-serif only)
  - card() context manager so every section renders inside a consistent
    bordered "card" container instead of floating on bare background
  - skeleton() helper for shimmer-style loading placeholders, since
    Streamlit has no built-in skeleton-loader primitive

Keeping this in one file means the look of every section is controlled
from a single place — change a card's border radius or the skeleton
shimmer speed once here, and it applies everywhere.
"""

from contextlib import contextmanager

import streamlit as st

# ----------------------------------------------------------------
# Palette (flat colors only, no gradients anywhere)
# ----------------------------------------------------------------

BG = "#0d1117"
CARD_BG = "#161b22"
CARD_BORDER = "#30363d"
TEXT_PRIMARY = "#e6edf3"
TEXT_MUTED = "#8b949e"
ACCENT = "#58a6ff"

FONT_STACK = "'Roboto', 'Helvetica Neue', Arial, sans-serif"


def inject_global_css():
    st.markdown(f"""
    <style>

    html, body, [class*="css"] {{
        font-family: {FONT_STACK};
    }}

    .main {{
        background: {BG};
    }}

    h1, h2, h3, h4, h5, h6, p, span, div, caption, label {{
        font-family: {FONT_STACK};
    }}

    /* ---------- Metric cards ---------- */
    div[data-testid="metric-container"] {{
        background: {CARD_BG};
        border: 1px solid {CARD_BORDER};
        padding: 18px;
        border-radius: 10px;
    }}

    div[data-testid="stMetricValue"] {{
        font-family: {FONT_STACK};
    }}

    /* ---------- Tables ---------- */
    thead tr th {{
        background: {CARD_BG} !important;
        font-family: {FONT_STACK};
    }}

    /* ---------- Section card wrapper (Streamlit's native bordered container) ---------- */
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background: {CARD_BG};
        border: 1px solid {CARD_BORDER} !important;
        border-radius: 12px !important;
    }}

    div[data-testid="stVerticalBlockBorderWrapper"] > div {{
        padding: 4px 6px;
    }}

    .rr-card-title {{
        font-size: 1.3rem;
        font-weight: 700;
        color: {TEXT_PRIMARY};
        margin-bottom: 2px;
    }}

    .rr-card-subtitle {{
        font-size: 0.88rem;
        color: {TEXT_MUTED};
        margin-bottom: 18px;
    }}

    /* ---------- Fixed-height image frame ---------- */
    .rr-image-frame {{
        width: 100%;
        border: 1px solid {CARD_BORDER};
        border-radius: 8px;
        overflow: hidden;
        display: flex;
        align-items: center;
        justify-content: center;
        background: {BG};
    }}

    .rr-image-frame img {{
        width: 100%;
        height: 100%;
        object-fit: contain;
    }}

    .rr-image-caption {{
        font-size: 0.82rem;
        color: {TEXT_MUTED};
        text-align: center;
        margin-top: 8px;
        margin-bottom: 22px;
    }}

    /* ---------- Skeleton pulse (flat color only, no gradient) ---------- */
    .rr-skeleton {{
        background-color: #1d2530;
        border: 1px solid {CARD_BORDER};
        border-radius: 8px;
        animation: rr-pulse 1.2s ease-in-out infinite;
    }}

    @keyframes rr-pulse {{
        0%   {{ opacity: 0.55; }}
        50%  {{ opacity: 1; }}
        100% {{ opacity: 0.55; }}
    }}

    .rr-skeleton-text {{
        height: 14px;
        margin-bottom: 10px;
        border-radius: 4px;
    }}

    .rr-skeleton-image {{
        height: 420px;
        width: 100%;
        margin-bottom: 22px;
    }}

    .rr-skeleton-row {{
        height: 32px;
        margin-bottom: 6px;
        border-radius: 4px;
    }}

    </style>
    """, unsafe_allow_html=True)


@contextmanager
def card(title: str = None, subtitle: str = None):
    """
    Wraps a section's content in a consistent bordered card.

    Uses Streamlit's native st.container(border=True) rather than manually
    injecting raw <div> HTML via st.markdown. Manually opening/closing a div
    across two separate st.markdown calls doesn't reliably wrap native
    Streamlit widgets (columns, images, tables) rendered in between — each
    st.markdown call produces its own isolated DOM node rather than a true
    parent, which left stray/unclosed boxes in the layout. A real container
    gives every child element a real shared DOM parent to render inside.

    Usage:
        with card("Performance Summary", "How the model scored overall"):
            st.table(df)
    """
    with st.container(border=True):
        if title:
            st.markdown(f'<div class="rr-card-title">{title}</div>', unsafe_allow_html=True)
        if subtitle:
            st.markdown(f'<div class="rr-card-subtitle">{subtitle}</div>', unsafe_allow_html=True)
        yield


def skeleton_text_block(lines: int = 1):
    bars = "".join(
        f'<div class="rr-skeleton rr-skeleton-text" style="width:{w}%;"></div>'
        for w in ([60] + [90] * (lines - 1) if lines > 1 else [60])
    )
    st.markdown(bars, unsafe_allow_html=True)


def skeleton_image(height: int = 420):
    st.markdown(
        f'<div class="rr-skeleton rr-skeleton-image" style="height:{height}px;"></div>',
        unsafe_allow_html=True,
    )


def skeleton_rows(n: int = 4):
    bars = "".join(f'<div class="rr-skeleton rr-skeleton-row"></div>' for _ in range(n))
    st.markdown(bars, unsafe_allow_html=True)


def framed_image(path: str, caption: str = None, height: int = 420):
    """Render an image inside a fixed-height bordered frame (object-fit: contain)
    so wide/tall images never stretch a section out of proportion.

    height: frame height in pixels. Use a taller frame (e.g. 320-380) for
    wide combined figures (input + prediction side-by-side in one image)
    so the detail in each half stays legible.
    """
    import base64
    import os

    if not os.path.exists(path):
        st.warning(f"Missing: {path}")
        return

    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()

    ext = os.path.splitext(path)[1].lstrip(".").lower()
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext

    html = (
        f'<div class="rr-image-frame" style="height:{height}px;">'
        f'<img src="data:image/{mime};base64,{encoded}" /></div>'
    )
    if caption:
        html += f'<div class="rr-image-caption">{caption}</div>'

    st.markdown(html, unsafe_allow_html=True)