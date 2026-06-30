"""
theme.py
--------
Shared visual language for the dashboard:
  - global CSS injection (flat colors, no gradients, sans-serif only)
  - card() context manager so every section renders inside a consistent
    bordered "card" container instead of floating on bare background
  - skeleton() helper for shimmer-style loading placeholders, since
    Streamlit has no built-in skeleton-loader primitive
  - chip() / render_chip_html_table() helpers for small colored
    status / risk-level badges

Keeping this in one file means the look of every section is controlled
from a single place — change a card's border radius or the skeleton
shimmer speed once here, and it applies everywhere.

-------------------------------------------------------------------------
LIGHT / DARK MODE
-------------------------------------------------------------------------
Every color below is defined as a CSS *variable*, with a dark set and a
light set. Which set lands in `:root` is decided in Python via
`st.context.theme.type` -- Streamlit's own read of the viewer's active
theme (their OS/browser preference, or their in-app theme choice if
they've made one). A `prefers-color-scheme` media query is layered in as
a same-paint fallback in case that API isn't available. Every rule in
this file reads colors through `var(--rr-*)`, never a hardcoded hex, so
the whole dashboard follows whichever mode the viewer is actually using.

Typography is intentionally left untouched: same Roboto stack, same
weights, same sizes as before. Only color changes between modes.
"""

from contextlib import contextmanager

import streamlit as st

# ----------------------------------------------------------------
# Palette (flat colors only, no gradients anywhere)
# Kept as plain Python constants too, in case other modules want the
# dark-mode hex directly (nothing currently does, but harmless to keep).
# ----------------------------------------------------------------

BG = "#0d1117"
CARD_BG = "#161b22"
CARD_BORDER = "#30363d"
TEXT_PRIMARY = "#e6edf3"
TEXT_MUTED = "#8b949e"
ACCENT = "#58a6ff"

FONT_STACK = "'Roboto', 'Helvetica Neue', Arial, sans-serif"


_DARK_VARS = """
        --rr-bg: #0d1117;
        --rr-bg-elevated: #0d1117;
        --rr-card: #161b22;
        --rr-card-hover: #1b2128;
        --rr-border: #30363d;
        --rr-text: #e6edf3;
        --rr-muted: #8b949e;
        --rr-accent: #58a6ff;
        --rr-accent-soft: rgba(88, 166, 255, 0.14);
        --rr-skeleton: #1d2530;

        --rr-good: #3fb950;
        --rr-good-soft: rgba(63, 185, 80, 0.14);
        --rr-warn: #d29922;
        --rr-warn-soft: rgba(210, 153, 34, 0.14);
        --rr-bad: #f85149;
        --rr-bad-soft: rgba(248, 81, 73, 0.14);

        --rr-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
"""

_LIGHT_VARS = """
        --rr-bg: #f6f7f9;
        --rr-bg-elevated: #ffffff;
        --rr-card: #ffffff;
        --rr-card-hover: #f9fafb;
        --rr-border: #d8dee4;
        --rr-text: #1c2128;
        --rr-muted: #5b6470;
        --rr-accent: #1f6feb;
        --rr-accent-soft: rgba(31, 111, 235, 0.10);
        --rr-skeleton: #e9ecef;

        --rr-good: #1a7f37;
        --rr-good-soft: rgba(26, 127, 55, 0.10);
        --rr-warn: #9a6700;
        --rr-warn-soft: rgba(154, 103, 0, 0.10);
        --rr-bad: #cf222e;
        --rr-bad-soft: rgba(207, 34, 46, 0.10);

        --rr-shadow: 0 1px 2px rgba(0, 0, 0, 0.06);
"""


def _active_theme_type() -> str:
    """
    Best-effort read of whether Streamlit is currently rendering in light
    or dark mode. st.context.theme.type reflects the viewer's real active
    theme -- their OS/browser preference, or their own in-app Settings ->
    theme choice if they've made one -- so the dashboard always matches
    what the viewer is actually seeing instead of guessing.

    Defaults to "dark" (this dashboard's original look) if the running
    Streamlit version doesn't expose st.context.theme for some reason, so
    older/newer Streamlit builds degrade gracefully instead of erroring.
    """
    try:
        return st.context.theme.type
    except Exception:
        return "dark"


def inject_global_css():
    active = _active_theme_type()
    active_vars = _LIGHT_VARS if active == "light" else _DARK_VARS
    fallback_vars = _DARK_VARS if active == "light" else _LIGHT_VARS

    st.markdown(f"""
    <style>

    /* ==========================================================
       THEME TOKENS
       :root carries whichever set matches Streamlit's *actual* active
       theme right now (from st.context.theme, set server-side above) --
       this is the source of truth and covers both the viewer's OS/browser
       preference and Streamlit's own in-app theme toggle.

       The prefers-color-scheme block below is only a same-paint-frame
       fallback for the rare case st.context.theme couldn't be read (e.g.
       a very old Streamlit build) -- it re-derives from the OS setting
       directly so the page is never left in the wrong palette.
       ========================================================== */
    :root {{
        {active_vars}
    }}

    @media (prefers-color-scheme: {"dark" if active == "light" else "light"}) {{
        :root {{
            {fallback_vars}
        }}
    }}

    html, body, [class*="css"] {{
        font-family: {FONT_STACK};
    }}

    .stApp, .main {{
        background: var(--rr-bg);
    }}

    h1, h2, h3, h4, h5, h6, p, span, div, caption, label {{
        font-family: {FONT_STACK};
    }}

    /* Default text color follows the theme so headings/captions that
       aren't inside our custom spans still read correctly in both modes. */
    h1, h2, h3, .stMarkdown, .stCaption, p {{
        color: var(--rr-text);
    }}

    a {{ color: var(--rr-accent); }}

    /* Thin accent rule under the page title -- the one "signature" flourish */
    .rr-accent-bar {{
        height: 3px;
        width: 64px;
        background: var(--rr-accent);
        border-radius: 2px;
        margin: 10px 0 18px 0;
    }}

    /* ---------- Metric cards ---------- */
    div[data-testid="metric-container"],
    div[data-testid="stMetric"] {{
        background: var(--rr-card);
        border: 1px solid var(--rr-border);
        padding: 18px;
        border-radius: 10px;
        box-shadow: var(--rr-shadow);
        transition: border-color 0.15s ease;
    }}

    div[data-testid="metric-container"]:hover,
    div[data-testid="stMetric"]:hover {{
        border-color: var(--rr-accent);
    }}

    div[data-testid="stMetricValue"] {{
        font-family: {FONT_STACK};
        color: var(--rr-text);
    }}

    div[data-testid="stMetricLabel"] {{
        color: var(--rr-muted);
    }}

    /* ---------- Tables (st.table / st.dataframe) ---------- */
    thead tr th {{
        background: var(--rr-card) !important;
        color: var(--rr-muted) !important;
        font-family: {FONT_STACK};
        border-bottom: 1px solid var(--rr-border) !important;
    }}

    tbody tr td {{
        color: var(--rr-text) !important;
        border-bottom: 1px solid var(--rr-border) !important;
    }}

    div[data-testid="stTable"] table,
    div[data-testid="stDataFrame"] {{
        background: var(--rr-card);
        border-radius: 8px;
    }}

    /* ---------- Section card wrapper (Streamlit's native bordered container) ---------- */
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background: var(--rr-card);
        border: 1px solid var(--rr-border) !important;
        border-radius: 12px !important;
        box-shadow: var(--rr-shadow);
    }}

    div[data-testid="stVerticalBlockBorderWrapper"] > div {{
        padding: 4px 6px;
    }}

    .rr-card-title {{
        font-size: 1.3rem;
        font-weight: 700;
        color: var(--rr-text);
        margin-bottom: 2px;
        display: flex;
        align-items: center;
        gap: 10px;
    }}

    .rr-card-title::before {{
        content: "";
        display: inline-block;
        width: 4px;
        height: 1.1em;
        background: var(--rr-accent);
        border-radius: 2px;
    }}

    .rr-card-subtitle {{
        font-size: 0.88rem;
        color: var(--rr-muted);
        margin-bottom: 18px;
        margin-left: 14px;
    }}

    /* ---------- Fixed-height image frame ---------- */
    .rr-image-frame-wrap {{
        width: 100%;
        display: flex;
        justify-content: center;
    }}

    .rr-image-frame {{
        border: 1px solid var(--rr-border);
        border-radius: 8px;
        overflow: hidden;
        display: flex;
        align-items: center;
        justify-content: center;
        background: var(--rr-bg-elevated);
    }}

    .rr-image-frame img {{
        width: 100%;
        height: 100%;
        object-fit: contain;
        display: block;
    }}

    .rr-image-caption {{
        font-size: 0.82rem;
        color: var(--rr-muted);
        text-align: center;
        margin-top: 8px;
        margin-bottom: 22px;
    }}

    /* ---------- Skeleton pulse (flat color only, no gradient) ---------- */
    .rr-skeleton {{
        background-color: var(--rr-skeleton);
        border: 1px solid var(--rr-border);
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

    /* ---------- Status / risk chips ---------- */
    .rr-chip {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        font-family: {FONT_STACK};
        line-height: 1.6;
        white-space: nowrap;
    }}

    .rr-chip-dot {{
        width: 6px;
        height: 6px;
        border-radius: 50%;
        flex: none;
    }}

    .rr-chip-good {{ background: var(--rr-good-soft); color: var(--rr-good); }}
    .rr-chip-good .rr-chip-dot {{ background: var(--rr-good); }}

    .rr-chip-warn {{ background: var(--rr-warn-soft); color: var(--rr-warn); }}
    .rr-chip-warn .rr-chip-dot {{ background: var(--rr-warn); }}

    .rr-chip-bad {{ background: var(--rr-bad-soft); color: var(--rr-bad); }}
    .rr-chip-bad .rr-chip-dot {{ background: var(--rr-bad); }}

    .rr-chip-neutral {{ background: var(--rr-accent-soft); color: var(--rr-accent); }}
    .rr-chip-neutral .rr-chip-dot {{ background: var(--rr-accent); }}

    /* ---------- Header team strip ---------- */
    .rr-team-strip {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 10px;
        margin: 18px 0 4px 0;
    }}

    .rr-team-label {{
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        color: var(--rr-muted);
        margin-right: 4px;
    }}

    .rr-team-badge {{
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 5px 12px 5px 6px;
        border-radius: 999px;
        background: var(--rr-card);
        border: 1px solid var(--rr-border);
        box-shadow: var(--rr-shadow);
    }}

    .rr-team-badge-lead {{
        border-color: var(--rr-accent);
    }}

    .rr-team-avatar {{
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: var(--rr-accent-soft);
        color: var(--rr-accent);
        font-size: 0.72rem;
        font-weight: 700;
        display: flex;
        align-items: center;
        justify-content: center;
        flex: none;
        font-family: {FONT_STACK};
    }}

    .rr-team-name {{
        font-size: 0.86rem;
        font-weight: 600;
        color: var(--rr-text);
        white-space: nowrap;
    }}

    .rr-team-role {{
        font-size: 0.74rem;
        color: var(--rr-muted);
        margin-left: 2px;
    }}

    .rr-team-meta {{
        font-size: 0.82rem;
        color: var(--rr-muted);
        margin-top: 8px;
    }}

    /* ---------- Footer ---------- */
    .rr-footer {{
        color: var(--rr-muted);
        font-size: 0.85rem;
        text-align: center;
        padding: 18px 0 6px 0;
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
    Streamlit widgets (columns, images, tables) rendered in between -- each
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


# Map known status / risk-level strings to a chip tone. Anything not
# recognized falls back to "neutral" so new label text never breaks.
_CHIP_TONE_MAP = {
    "healthy": "good",
    "low": "good",
    "degraded": "warn",
    "moderate": "warn",
    "stressed": "warn",
    "critical": "bad",
}


def chip(label: str, tone: str = None) -> str:
    """
    Build the HTML for a small colored pill badge, e.g. for a risk level
    ("Critical" / "Moderate" / "Low") or stress-test status ("Healthy" /
    "Degraded" / "Stressed" / "Critical").

    tone is auto-detected from the label text (case-insensitive) when not
    given explicitly, so existing data_loader.py string values work as-is.
    Falls back to a neutral accent-colored chip for unrecognized labels.
    """
    resolved_tone = tone or _CHIP_TONE_MAP.get(str(label).strip().lower(), "neutral")
    return (
        f'<span class="rr-chip rr-chip-{resolved_tone}">'
        f'<span class="rr-chip-dot"></span>{label}</span>'
    )


def _initials(name: str) -> str:
    """First letter of up to the first two words of a name, e.g.
    'Pritam Thopate' -> 'PT', 'NullPointer!' -> 'N'."""
    words = [w for w in name.replace("!", "").split() if w]
    letters = "".join(w[0] for w in words[:2])
    return letters.upper() or "?"


def render_team_strip(team_name: str, members: list, meta: str = None):
    """
    Render a compact "team credit" strip for the header: a small uppercase
    label, then one rounded badge per member (initials avatar + name +
    optional role), plus an optional line of meta text underneath (e.g.
    college name / event name).

    members: list of dicts like {"name": "Pritam Thopate", "role": "Lead"}.
    A member without a "role" key just shows the name with no role text.
    The team name itself doesn't get a badge -- it's the section label.
    """
    badges = []
    for member in members:
        name = member.get("name", "")
        role = member.get("role")
        is_lead = bool(role) and role.strip().lower() == "lead"
        role_html = f'<span class="rr-team-role">{role}</span>' if role else ""
        badge_class = "rr-team-badge rr-team-badge-lead" if is_lead else "rr-team-badge"
        badges.append(
            f'<span class="{badge_class}">'
            f'<span class="rr-team-avatar">{_initials(name)}</span>'
            f'<span class="rr-team-name">{name}</span>{role_html}'
            f'</span>'
        )

    html = (
        f'<div class="rr-team-strip">'
        f'<span class="rr-team-label">{team_name}</span>'
        f'{"".join(badges)}'
        f'</div>'
    )
    if meta:
        html += f'<div class="rr-team-meta">{meta}</div>'

    st.markdown(html, unsafe_allow_html=True)


def render_chip_html_table(df, chip_columns):
    """
    Render a DataFrame as an HTML table with selected columns rendered as
    colored chips instead of plain text. Used for Top Critical Nodes /
    Stress Test Summary so risk/status read as a glance-able color, not
    just another text cell.

    df: pandas DataFrame
    chip_columns: list of column names to render as chips
    """
    headers = "".join(f"<th>{col}</th>" for col in df.columns)
    rows_html = []
    for _, row in df.iterrows():
        cells = []
        for col in df.columns:
            value = row[col]
            if col in chip_columns:
                cells.append(f"<td>{chip(value)}</td>")
            else:
                cells.append(f"<td>{value}</td>")
        rows_html.append(f"<tr>{''.join(cells)}</tr>")

    table_html = f"""
    <div class="rr-html-table-wrap">
        <table class="rr-html-table">
            <thead><tr>{headers}</tr></thead>
            <tbody>{''.join(rows_html)}</tbody>
        </table>
    </div>
    <style>
        .rr-html-table-wrap {{
            overflow-x: auto;
            border: 1px solid var(--rr-border);
            border-radius: 8px;
        }}
        .rr-html-table {{
            width: 100%;
            border-collapse: collapse;
            font-family: {FONT_STACK};
        }}
        .rr-html-table thead tr th {{
            text-align: left;
            padding: 10px 16px;
            background: var(--rr-card) !important;
            color: var(--rr-muted) !important;
            font-weight: 600;
            font-size: 0.85rem;
            border-bottom: 1px solid var(--rr-border) !important;
        }}
        .rr-html-table tbody tr td {{
            padding: 10px 16px;
            color: var(--rr-text) !important;
            border-bottom: 1px solid var(--rr-border) !important;
            font-size: 0.92rem;
        }}
        .rr-html-table tbody tr:last-child td {{
            border-bottom: none !important;
        }}
        .rr-html-table tbody tr:hover {{
            background: var(--rr-card-hover);
        }}
    </style>
    """
    st.markdown(table_html, unsafe_allow_html=True)


def framed_image(path: str, caption: str = None, height: int = 420, fit: str = "auto"):
    """Render an image inside a bordered frame, centered in its column.

    height: frame height in pixels.
    fit:
      - "auto" (default): frame width is computed from the image's real
        aspect ratio so the box hugs the image -- no large empty margins
        for images that aren't ultra-wide.
      - "full": frame stretches to the full column width regardless of
        aspect ratio (old behavior) -- use for images you specifically
        want to fill the card edge-to-edge.

    Reads the image's actual pixel dimensions via Pillow so the frame's
    proportions always match what's really in the file, rather than
    assuming every generalization sample has the same wide aspect ratio.
    """
    import base64
    import os
    from PIL import Image

    if not os.path.exists(path):
        st.warning(f"Missing: {path}")
        return

    with open(path, "rb") as f:
        raw = f.read()
    encoded = base64.b64encode(raw).decode()

    ext = os.path.splitext(path)[1].lstrip(".").lower()
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext

    if fit == "full":
        frame_style = f"height:{height}px; width:100%;"
    else:
        try:
            with Image.open(path) as im:
                w, h = im.size
            aspect = w / h if h else 1.0
        except Exception:
            aspect = 16 / 9
        # Cap how wide the frame can get even for very wide images, so a
        # single sample never overwhelms the card on large screens.
        width_px = min(height * aspect, 1100)
        frame_style = f"height:{height}px; width:{width_px:.0f}px; max-width:100%;"

    html = (
        f'<div class="rr-image-frame-wrap">'
        f'<div class="rr-image-frame" style="{frame_style}">'
        f'<img src="data:image/{mime};base64,{encoded}" /></div>'
        f'</div>'
    )
    if caption:
        html += f'<div class="rr-image-caption">{caption}</div>'

    st.markdown(html, unsafe_allow_html=True)