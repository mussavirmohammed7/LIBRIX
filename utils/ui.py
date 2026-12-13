"""
ui.py - the LIBRIX design system: theme CSS, icons and reusable UI components.

All custom HTML in LIBRIX is built here. Any text that comes from the database
is passed through ``html.escape`` before it is placed inside HTML, so a book
title can never inject markup into the page.
"""

from html import escape

import streamlit as st

from database import CATEGORIES, LOW_STOCK_THRESHOLD
from utils.helpers import format_number, stock_status

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------

COLORS = {
    "bg": "#0A0E1F",
    "surface": "#121933",
    "surface_2": "#171F3F",
    "border": "rgba(148, 156, 255, 0.14)",
    "text": "#E7E9F5",
    "muted": "#9AA2C4",
    "faint": "#6B7399",
    "violet": "#8B5CF6",
    "violet_soft": "#9887EF",
    "blue": "#3B82F6",
}

# One fixed colour per category (identity never changes with rank or filters).
# This order passed a colour-vision-deficiency check against the dark card surface.
CATEGORY_COLORS = {
    "Programming": "#9887EF",
    "Artificial Intelligence": "#E76624",
    "Data Science": "#00A888",
    "Mathematics": "#D28E05",
    "Electronics": "#338CED",
    "Management": "#E24D8B",
}

STATUS_STYLES = {
    "In Stock": {"color": "#22C55E", "icon": "check"},
    "Low Stock": {"color": "#F2A600", "icon": "alert"},
    "Out of Stock": {"color": "#EF6B6B", "icon": "x"},
}

# ---------------------------------------------------------------------------
# Icons (Lucide-style line icons, drawn as inline SVG)
# ---------------------------------------------------------------------------

_ICON_PATHS = {
    "book": '<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>',
    "layers": '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/>',
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.48 12.89 17 22l-5-3-5 3 1.52-9.11"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.46 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
    "trending": '<path d="m22 7-8.5 8.5-5-5L2 17"/><path d="M16 7h6v6"/>',
    "trending_down": '<path d="m22 17-8.5-8.5-5 5L2 7"/><path d="M16 17h6v-6"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "x": '<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
    "trash": '<path d="M3 6h18"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><path d="M10 11v6"/><path d="M14 11v6"/>',
    "inbox": '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "plus": '<circle cx="12" cy="12" r="10"/><path d="M8 12h8"/><path d="M12 8v8"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "pie": '<path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/>',
    "table": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18"/><path d="M3 15h18"/><path d="M12 3v18"/>',
    "percent": '<path d="M19 5 5 19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
    "hash": '<path d="M4 9h16"/><path d="M4 15h16"/><path d="M10 3 8 21"/><path d="M16 3l-2 18"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "tag": '<path d="M12.59 2.59A2 2 0 0 0 11.17 2H4a2 2 0 0 0-2 2v7.17a2 2 0 0 0 .59 1.42l8.7 8.7a2.43 2.43 0 0 0 3.42 0l6.58-6.58a2.43 2.43 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
    "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7z"/><path d="M14 2v5h5"/>',
}


def icon(name, size=18, color="currentColor", stroke=1.8):
    """Return an inline SVG icon."""
    paths = _ICON_PATHS.get(name, _ICON_PATHS["book"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{stroke}" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
    )


LOGO_SVG = (
    '<svg width="38" height="38" viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<defs><linearGradient id="lxg" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#8B5CF6"/><stop offset="1" stop-color="#3B82F6"/></linearGradient></defs>'
    '<rect width="40" height="40" rx="11" fill="url(#lxg)"/>'
    '<path d="M11 11v18h10" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M24 11l6 9-6 9" stroke="#fff" stroke-opacity=".75" stroke-width="3" fill="none" '
    'stroke-linecap="round" stroke-linejoin="round"/></svg>'
)


def _html(markup):
    """
    Render HTML. Lines are stripped of indentation first, because Markdown
    treats indented lines as code blocks.
    """
    compact = "".join(line.strip() for line in markup.splitlines())
    st.markdown(compact, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Global theme
# ---------------------------------------------------------------------------

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

:root {
  --lx-bg: #0A0E1F;
  --lx-surface: #121933;
  --lx-surface-2: #171F3F;
  --lx-border: rgba(148, 156, 255, 0.14);
  --lx-border-strong: rgba(148, 156, 255, 0.28);
  --lx-text: #E7E9F5;
  --lx-muted: #9AA2C4;
  --lx-faint: #6B7399;
  --lx-violet: #8B5CF6;
  --lx-blue: #3B82F6;
  --lx-radius: 16px;
  --lx-shadow: 0 1px 0 rgba(255,255,255,0.03) inset, 0 10px 30px -12px rgba(0,0,0,0.55);
}

html, body, [class*="css"], .stApp, .stMarkdown, button, input, textarea, select {
  font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
}

.stApp {
  background:
    radial-gradient(1100px 520px at 85% -12%, rgba(139, 92, 246, 0.16), transparent 60%),
    radial-gradient(900px 480px at -10% 8%, rgba(59, 130, 246, 0.10), transparent 60%),
    var(--lx-bg);
}

/* Hide Streamlit chrome that makes the app look like a demo */
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stStatusWidget"] { visibility: hidden; height: 0; }
header[data-testid="stHeader"] { background: transparent; }

/* Keep sidebar toggle / expand controls accessible when collapsed */
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarHeader"] button {
  display: inline-flex !important;
  visibility: visible !important;
  opacity: 1 !important;
  z-index: 999999 !important;
}

.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1280px; }

h1, h2, h3, h4 { font-family: 'Plus Jakarta Sans', 'Inter', 'Segoe UI', sans-serif; letter-spacing: -0.01em; color: var(--lx-text); }

/* ---------------- Sidebar ---------------- */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0D1228 0%, #0B0F22 100%);
  border-right: 1px solid var(--lx-border);
}
section[data-testid="stSidebar"] > div { padding-top: 0.4rem; }
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.15rem; }
section[data-testid="stSidebar"] [data-testid="stElementContainer"]:has(.lx-side-card) { margin-top: 0.6rem; }
[data-testid="stSidebarNav"] { display: none; }

.lx-brand { display: flex; align-items: center; gap: 12px; padding: 6px 6px 18px 6px; }
.lx-brand-name { font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800; font-size: 1.28rem; letter-spacing: 0.08em; color: #fff; line-height: 1.1; }
.lx-brand-sub { font-size: 0.72rem; color: var(--lx-muted); letter-spacing: 0.02em; }
.lx-nav-label { font-size: 0.68rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.12em; color: var(--lx-faint); margin: 6px 8px 10px 8px; }

[data-testid="stSidebar"] [data-testid="stPageLink"] a {
  border-radius: 10px; padding: 0.5rem 0.7rem; margin: 2px 0;
  border: 1px solid transparent; transition: background 0.18s ease, border-color 0.18s ease;
}
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { background: rgba(139, 92, 246, 0.10); border-color: var(--lx-border); }
[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"],
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"][aria-current="page"] {
  background: linear-gradient(90deg, rgba(139, 92, 246, 0.22), rgba(59, 130, 246, 0.10));
  border-color: var(--lx-border-strong); box-shadow: inset 3px 0 0 #8B5CF6;
}
[data-testid="stSidebar"] [data-testid="stPageLink"] p { font-size: 0.92rem; font-weight: 500; color: var(--lx-text); }

.lx-side-card {
  margin-top: 18px; padding: 14px 14px; border-radius: 14px;
  background: rgba(255,255,255,0.025); border: 1px solid var(--lx-border);
}
.lx-side-row { display: flex; align-items: center; justify-content: space-between; font-size: 0.8rem; color: var(--lx-muted); padding: 3px 0; }
.lx-side-row b { color: var(--lx-text); font-weight: 600; }
.lx-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }
.lx-side-foot { margin-top: 16px; font-size: 0.72rem; color: var(--lx-faint); text-align: center; line-height: 1.5; }

/* ---------------- Page header ---------------- */
.lx-header { display: flex; align-items: flex-end; justify-content: space-between; gap: 16px; flex-wrap: wrap; margin-bottom: 1.4rem; }
.lx-eyebrow { display: inline-flex; align-items: center; gap: 8px; font-size: 0.74rem; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: #B9A7FF; margin-bottom: 6px; }
.lx-title { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.75rem; font-weight: 700; color: var(--lx-text); margin: 0; line-height: 1.2; }
.lx-subtitle { color: var(--lx-muted); font-size: 0.95rem; margin-top: 6px; max-width: 720px; }

.lx-hero {
  position: relative; overflow: hidden; border-radius: 20px; padding: 24px 28px; margin-bottom: 1.2rem;
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.20) 0%, rgba(59, 130, 246, 0.10) 55%, rgba(18, 25, 51, 0.6) 100%);
  border: 1px solid var(--lx-border-strong); box-shadow: var(--lx-shadow);
}
.lx-hero::after {
  content: ""; position: absolute; right: -80px; top: -80px; width: 260px; height: 260px; border-radius: 50%;
  background: radial-gradient(circle, rgba(139, 92, 246, 0.35), transparent 70%);
}
.lx-hero-title { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.9rem; line-height: 1.2; font-weight: 800; color: #fff; margin: 0; letter-spacing: -0.01em; }
.lx-hero-tag { color: #CFC6FF; font-size: 0.98rem; margin-top: 6px; font-weight: 500; }
.lx-hero-meta { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 16px; position: relative; z-index: 1; }
.lx-chip {
  display: inline-flex; align-items: center; gap: 6px; font-size: 0.78rem; color: var(--lx-text);
  padding: 5px 11px; border-radius: 999px; background: rgba(10, 14, 31, 0.45); border: 1px solid var(--lx-border);
}

/* ---------------- Cards ---------------- */
.lx-card {
  background: linear-gradient(180deg, rgba(23, 31, 63, 0.85), rgba(18, 25, 51, 0.85));
  border: 1px solid var(--lx-border); border-radius: var(--lx-radius); padding: 18px 20px;
  box-shadow: var(--lx-shadow); transition: border-color 0.2s ease, transform 0.2s ease;
  backdrop-filter: blur(6px);
}
.lx-card:hover { border-color: var(--lx-border-strong); }

.lx-kpi { position: relative; overflow: hidden; height: 140px; display: flex; flex-direction: column; justify-content: space-between; margin-bottom: 1rem; }
.lx-kpi:hover { transform: translateY(-2px); }
.lx-kpi-top { display: flex; align-items: center; justify-content: space-between; }
.lx-kpi::before { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px; background: var(--kpi-accent, #8B5CF6); opacity: 0.55; }
.lx-kpi-label { font-size: 0.8rem; font-weight: 500; color: var(--lx-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; min-width: 0; padding-right: 8px; }
.lx-kpi-meter { height: 4px; border-radius: 99px; background: rgba(148, 156, 255, 0.12); margin-top: 8px; overflow: hidden; }
.lx-kpi-meter > span { display: block; height: 100%; border-radius: 99px; }
.lx-kpi-icon { flex: 0 0 34px; width: 34px; height: 34px; border-radius: 10px; display: flex; align-items: center; justify-content: center; }
.lx-kpi-value { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.95rem; font-weight: 700; color: #fff; line-height: 1.1; margin-top: 10px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lx-kpi-value.sm { font-size: 1.08rem; margin-top: 16px; }
.lx-kpi-note { font-size: 0.76rem; color: var(--lx-faint); margin-top: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.lx-section-title { display: flex; align-items: center; gap: 10px; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.02rem; font-weight: 700; color: var(--lx-text); margin: 0 0 2px 0; }
.lx-section-sub { font-size: 0.8rem; color: var(--lx-faint); margin-bottom: 12px; }

/* Highlight card (most available book) */
.lx-feature {
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.16), rgba(59, 130, 246, 0.06) 60%, rgba(18, 25, 51, 0.9));
  border: 1px solid var(--lx-border-strong); border-radius: var(--lx-radius); padding: 20px 22px; box-shadow: var(--lx-shadow);
  margin-bottom: 1rem;
}
.lx-feature-title { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.25rem; font-weight: 700; color: #fff; margin: 8px 0 2px 0; }
.lx-feature-author { color: var(--lx-muted); font-size: 0.9rem; }
.lx-feature-num { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 2.6rem; font-weight: 800; color: #fff; line-height: 1; }
.lx-feature-row { display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.lx-tie { margin-top: 12px; padding-top: 12px; border-top: 1px dashed var(--lx-border); font-size: 0.82rem; color: var(--lx-muted); }

/* List rows inside cards */
.lx-list { display: flex; flex-direction: column; }
.lx-row {
  display: flex; align-items: center; gap: 12px; padding: 10px 6px; border-bottom: 1px solid rgba(148, 156, 255, 0.07);
  border-radius: 8px; transition: background 0.15s ease;
}
.lx-row:last-child { border-bottom: none; }
.lx-row:hover { background: rgba(139, 92, 246, 0.06); }
.lx-list-bars .lx-row { padding: 8px 6px; }
.lx-rank { width: 26px; height: 26px; flex: 0 0 26px; border-radius: 8px; background: rgba(139, 92, 246, 0.15); color: #CFC6FF; font-size: 0.78rem; font-weight: 700; display: flex; align-items: center; justify-content: center; }
.lx-row-main { flex: 1; min-width: 0; }
.lx-row-title { font-size: 0.9rem; font-weight: 600; color: var(--lx-text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lx-row-sub { font-size: 0.76rem; color: var(--lx-faint); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lx-row-val { font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 700; color: var(--lx-text); font-size: 0.95rem; text-align: right; white-space: nowrap; }
.lx-sep { display: inline-block; width: 3px; height: 3px; border-radius: 50%; background: var(--lx-faint); margin: 0 7px 2px 7px; vertical-align: middle; }
.lx-dot-sm { display: inline-block; width: 7px; height: 7px; border-radius: 50%; margin-right: 5px; vertical-align: 0; }
.lx-row-val small { display: block; font-family: 'Inter', sans-serif; font-weight: 500; color: var(--lx-faint); font-size: 0.68rem; }

.lx-cat { display: inline-flex; align-items: center; gap: 6px; font-size: 0.74rem; font-weight: 500; color: var(--lx-text); padding: 3px 9px; border-radius: 999px; background: rgba(255,255,255,0.04); border: 1px solid var(--lx-border); white-space: nowrap; }
.lx-cat i { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }
.lx-status { display: inline-flex; align-items: center; gap: 5px; font-size: 0.72rem; font-weight: 600; padding: 3px 9px; border-radius: 999px; white-space: nowrap; }

/* Tips card */
.lx-tips { margin-top: 1rem; }
.lx-tips-title { font-weight: 600; color: var(--lx-text); font-size: 0.9rem; margin-bottom: 8px; }
.lx-tips ul { list-style: none; padding: 0; margin: 0; }
.lx-tips li { display: flex; gap: 10px; align-items: flex-start; font-size: 0.84rem; color: var(--lx-muted); padding: 5px 0; margin: 0; }
.lx-tips li svg { flex: 0 0 15px; margin-top: 2px; }

/* Empty state */
.lx-empty { text-align: center; padding: 34px 20px; border: 1px dashed var(--lx-border-strong); border-radius: var(--lx-radius); background: rgba(255,255,255,0.015); margin-bottom: 1rem; }
.lx-empty-icon { width: 52px; height: 52px; margin: 0 auto 12px auto; border-radius: 14px; display: flex; align-items: center; justify-content: center; background: rgba(139, 92, 246, 0.12); }
.lx-empty-title { font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 700; color: var(--lx-text); font-size: 1.02rem; }
.lx-empty-text { color: var(--lx-muted); font-size: 0.86rem; margin-top: 4px; max-width: 440px; margin-left: auto; margin-right: auto; }

/* Notice banners */
.lx-notice { display: flex; gap: 12px; align-items: flex-start; padding: 14px 16px; border-radius: 14px; margin-bottom: 1rem; border: 1px solid; }
.lx-notice-title { font-weight: 600; font-size: 0.92rem; color: #fff; }
.lx-notice-text { font-size: 0.84rem; color: var(--lx-muted); margin-top: 2px; }
.lx-notice.success { background: rgba(34, 197, 94, 0.08); border-color: rgba(34, 197, 94, 0.35); }
.lx-notice.error { background: rgba(239, 107, 107, 0.08); border-color: rgba(239, 107, 107, 0.4); }
.lx-notice.warning { background: rgba(242, 166, 0, 0.08); border-color: rgba(242, 166, 0, 0.38); }
.lx-notice.info { background: rgba(59, 130, 246, 0.08); border-color: rgba(59, 130, 246, 0.35); }

/* Key-value grid on Database Status */
.lx-kv { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
@media (max-width: 1000px) { .lx-kv { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.lx-kv-item { padding: 14px 16px; border-radius: 12px; background: rgba(255,255,255,0.025); border: 1px solid var(--lx-border); }
.lx-kv-label { font-size: 0.74rem; color: var(--lx-faint); text-transform: uppercase; letter-spacing: 0.08em; font-weight: 600; }
.lx-kv-value { font-size: 1.02rem; color: var(--lx-text); font-weight: 600; margin-top: 4px; display: flex; align-items: center; gap: 8px; }

.lx-code {
  font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace; font-size: 0.8rem; color: #CFC6FF;
  background: rgba(10, 14, 31, 0.7); border: 1px solid var(--lx-border); border-radius: 12px; padding: 14px 16px;
  white-space: pre; overflow-x: auto; line-height: 1.6;
}

/* Dashboard header */
.lx-dash-hero { display: flex; gap: 28px; align-items: stretch; flex-wrap: wrap; }
.lx-dash-main { flex: 1 1 360px; min-width: 0; position: relative; z-index: 1; }
.lx-dash-summary { color: #D9DCF0; font-size: 1.02rem; line-height: 1.6; margin-top: 8px; max-width: 640px; }
.lx-dash-summary b { color: #fff; font-weight: 700; }
.lx-dash-updated { display: inline-flex; align-items: center; gap: 6px; margin-top: 14px; font-size: 0.76rem; color: #8B93BD; }
.lx-health {
  flex: 0 1 300px; min-width: 250px; position: relative; z-index: 1; align-self: center;
  background: rgba(10, 14, 31, 0.45); border: 1px solid var(--lx-border); border-radius: 14px; padding: 16px 18px;
}
.lx-health-label { font-size: 0.72rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: var(--lx-faint); }
.lx-health-num { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.9rem; font-weight: 800; color: #fff; margin-top: 4px; }
.lx-health-num small { font-family: 'Inter', sans-serif; font-size: 0.8rem; font-weight: 500; color: var(--lx-muted); }
.lx-health-bar { display: flex; gap: 3px; height: 10px; border-radius: 99px; overflow: hidden; margin: 10px 0 10px 0; background: rgba(148,156,255,0.12); }
.lx-health-bar span { display: block; height: 100%; }
.lx-health-legend { display: flex; flex-wrap: wrap; gap: 4px 14px; }
.lx-health-key { display: inline-flex; align-items: center; gap: 6px; font-size: 0.76rem; color: var(--lx-muted); }
.lx-health-key i { width: 8px; height: 8px; border-radius: 2px; display: inline-block; }
.lx-health-key b { color: var(--lx-text); }

/* Featured KPI */
.lx-kpi-featured {
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.30), rgba(59, 130, 246, 0.16) 70%, rgba(18, 25, 51, 0.9));
  border-color: var(--lx-border-strong);
}
.lx-kpi-featured .lx-kpi-label { color: #E2DBFF; }

/* Spotlight extras */
.lx-feature-figure { text-align: right; }
.lx-feature-share { height: 6px; border-radius: 99px; background: rgba(148, 156, 255, 0.14); margin-top: 16px; overflow: hidden; }
.lx-feature-share span { display: block; height: 100%; border-radius: 99px; background: linear-gradient(90deg, #8B5CF6, #3B82F6); }
.lx-feature-facts { display: flex; flex-direction: column; gap: 3px; margin-top: 10px; font-size: 0.82rem; color: var(--lx-muted); }
.lx-feature-facts b { color: var(--lx-text); }

/* Row comparison bar */
.lx-row-bar { height: 4px; border-radius: 99px; background: rgba(148, 156, 255, 0.1); margin-top: 6px; overflow: hidden; }
.lx-row-bar span { display: block; height: 100%; border-radius: 99px; opacity: 0.85; }

/* Insight line above charts */
.lx-insight { display: flex; gap: 8px; align-items: center; font-size: 0.86rem; color: var(--lx-muted); padding: 2px 6px 8px 6px; }
.lx-insight b { color: var(--lx-text); }

/* Donut legend */
.lx-legend { display: flex; flex-direction: column; gap: 2px; padding: 0 4px 6px 4px; }
.lx-legend-row { display: grid; grid-template-columns: 1fr 48px 56px 56px; align-items: center; font-size: 0.84rem; padding: 5px 8px; line-height: 1.4; border-radius: 8px; transition: background 0.15s ease; }
.lx-legend-row:hover { background: rgba(139, 92, 246, 0.07); }
.lx-legend-name { color: var(--lx-text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lx-legend-val { text-align: right; font-weight: 600; color: var(--lx-text); font-variant-numeric: tabular-nums; }
.lx-legend-pct { text-align: right; color: var(--lx-muted); font-variant-numeric: tabular-nums; }
.lx-legend-head { font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--lx-faint); font-weight: 600; padding-bottom: 2px; }
.lx-legend-head:hover { background: transparent; }
.lx-legend-head span:not(:first-child) { text-align: right; }

/* ---------------- Data tables ---------------- */
.lx-table-wrap { border: 1px solid var(--lx-border); border-radius: 14px; overflow: auto; background: rgba(18, 25, 51, 0.7); margin-bottom: 0.6rem; }
.lx-table { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 0.87rem; min-width: 640px; }
.lx-table thead th {
  position: sticky; top: 0; z-index: 1; background: #161D3C; color: var(--lx-faint); font-size: 0.7rem; font-weight: 600;
  text-transform: uppercase; letter-spacing: 0.08em; text-align: left; padding: 12px 14px; border-bottom: 1px solid var(--lx-border); white-space: nowrap;
}
.lx-table th.num, .lx-table td.num { text-align: right; }
.lx-table th, .lx-table td { border-top: none !important; border-left: none !important; border-right: none !important; background-clip: padding-box; }
.lx-table tr { background: transparent; }
.lx-table tbody td { padding: 10px 14px; border-bottom: 1px solid rgba(148, 156, 255, 0.07); color: var(--lx-text); vertical-align: middle; }
.lx-table tbody tr:last-child td { border-bottom: none; }
.lx-table tbody tr { transition: background 0.15s ease; }
.lx-table tbody tr:hover { background: rgba(139, 92, 246, 0.07); }
.lx-id { font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace; color: var(--lx-faint); font-size: 0.8rem; }
.lx-strong { font-weight: 600; }
.lx-books { table-layout: fixed; min-width: 760px; }
.lx-books td { overflow-wrap: anywhere; }
.lx-table td.lx-nowrap { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lx-muted { color: var(--lx-muted); }
.lx-bar { display: flex; align-items: center; gap: 10px; justify-content: flex-end; }
.lx-bar-track { width: 72px; height: 6px; border-radius: 99px; background: rgba(148, 156, 255, 0.12); overflow: hidden; flex: 0 0 72px; }
.lx-bar-fill { height: 100%; border-radius: 99px; background: linear-gradient(90deg, #8B5CF6, #3B82F6); }
.lx-bar-num { min-width: 34px; text-align: right; font-weight: 600; font-variant-numeric: tabular-nums; }

/* ---------------- Native widgets ---------------- */
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within {
  border-color: rgba(139, 92, 246, 0.7) !important; box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.18) !important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] p { font-size: 0.9rem; color: var(--lx-muted); line-height: 1.6; }
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] strong { color: var(--lx-text); }
[data-testid="stVerticalBlockBorderWrapper"] { border-color: var(--lx-border) !important; border-radius: var(--lx-radius) !important; background: rgba(18, 25, 51, 0.55); }
[data-testid="stMain"] [data-testid="stPageLink"] a {
  border: 1px solid var(--lx-border-strong); border-radius: 10px; padding: 0.45rem 0.9rem; background: rgba(139, 92, 246, 0.08);
  transition: background 0.18s ease, border-color 0.18s ease;
}
[data-testid="stMain"] [data-testid="stPageLink"] a:hover { background: rgba(139, 92, 246, 0.18); border-color: var(--lx-violet); }
[data-testid="stSegmentedControl"] button { font-size: 0.84rem; }
[data-testid="stCheckbox"] label p { font-size: 0.86rem; color: var(--lx-muted); }
[data-testid="stForm"] {
  background: linear-gradient(180deg, rgba(23, 31, 63, 0.85), rgba(18, 25, 51, 0.85));
  border: 1px solid var(--lx-border); border-radius: var(--lx-radius); padding: 22px 22px 10px 22px; box-shadow: var(--lx-shadow);
}
[data-testid="stWidgetLabel"] p { font-size: 0.84rem; font-weight: 500; color: var(--lx-muted); }
.stTextInput input, .stNumberInput input, [data-baseweb="select"] > div {
  background: rgba(10, 14, 31, 0.55) !important; border-radius: 10px !important;
}
.stTextInput input, .stNumberInput input, [data-baseweb="select"] div, [data-baseweb="select"] input { font-size: 0.9rem !important; }
[data-baseweb="input"], [data-baseweb="select"] > div { border-color: var(--lx-border) !important; }

.stButton button, .stDownloadButton button, [data-testid="stFormSubmitButton"] button {
  border-radius: 10px; font-weight: 600; transition: all 0.18s ease; border: 1px solid var(--lx-border-strong);
}
[data-testid="stFormSubmitButton"] button, .stButton button[kind="primary"] {
  background: linear-gradient(135deg, #8B5CF6, #6366F1 55%, #3B82F6); border: none; color: #fff;
  box-shadow: 0 8px 22px -10px rgba(139, 92, 246, 0.8);
}
[data-testid="stFormSubmitButton"] button:hover, .stButton button[kind="primary"]:hover { filter: brightness(1.08); transform: translateY(-1px); }
.stDownloadButton button:hover, .stButton button[kind="secondary"]:hover { border-color: var(--lx-violet); color: #fff; }

[data-testid="stDataFrame"] { border: 1px solid var(--lx-border); border-radius: 14px; overflow: hidden; }
[data-testid="stPlotlyChart"] { border-radius: 14px; }
[data-testid="stExpander"] { border: 1px solid var(--lx-border); border-radius: 14px; background: rgba(255,255,255,0.015); }
[data-testid="stAlert"] { border-radius: 12px; }
hr { border-color: var(--lx-border); }

@media (max-width: 900px) {
  .lx-title, .lx-hero-title { font-size: 1.45rem; }
  .lx-kpi-value { font-size: 1.6rem; }
  .block-container { padding-left: 1rem; padding-right: 1rem; }
}
@media (max-width: 640px) {
  .lx-row .lx-cat, .lx-row .lx-status { display: none; }
  .lx-hero { padding: 20px; }
}
</style>
"""


def apply_theme():
    """Inject the LIBRIX stylesheet. Called once per run from app.py."""
    st.markdown(_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Components
# ---------------------------------------------------------------------------

def sidebar_brand():
    _html(f"""
    <div class="lx-brand">
      {LOGO_SVG}
      <div>
        <div class="lx-brand-name">LIBRIX</div>
        <div class="lx-brand-sub">Smart Library Management System</div>
      </div>
    </div>
    <div class="lx-nav-label">Workspace</div>
    """)


def sidebar_status(connected, records, copies):
    dot = "#22C55E" if connected else "#EF6B6B"
    label = "Connected" if connected else "Unavailable"
    _html(f"""
    <div class="lx-side-card">
      <div class="lx-side-row"><span><span class="lx-dot" style="background:{dot}"></span>library.db</span><b>{label}</b></div>
      <div class="lx-side-row"><span>Book records</span><b>{format_number(records)}</b></div>
      <div class="lx-side-row"><span>Available copies</span><b>{format_number(copies)}</b></div>
    </div>
    <div class="lx-side-foot">ABC Engineering College Library<br>Every Book. Every Record. One Intelligent Library.</div>
    """)


def page_header(eyebrow, title, subtitle, icon_name="book"):
    _html(f"""
    <div class="lx-header">
      <div>
        <div class="lx-eyebrow">{icon(icon_name, 14, "#B9A7FF")}{escape(eyebrow)}</div>
        <div class="lx-title" role="heading" aria-level="1">{escape(title)}</div>
        <div class="lx-subtitle">{escape(subtitle)}</div>
      </div>
    </div>
    """)


def hero(records, copies, categories):
    _html(f"""
    <div class="lx-hero">
      <div class="lx-eyebrow">{icon("activity", 14, "#B9A7FF")}Library overview</div>
      <div class="lx-hero-title" role="heading" aria-level="1">Welcome to LIBRIX</div>
      <div class="lx-hero-tag">Every Book. Every Record. One Intelligent Library.</div>
      <div class="lx-hero-meta">
        <span class="lx-chip">{icon("database", 14, "#B9A7FF")}Live from library.db</span>
        <span class="lx-chip">{icon("book", 14, "#B9A7FF")}{format_number(records)} records</span>
        <span class="lx-chip">{icon("layers", 14, "#B9A7FF")}{format_number(copies)} copies</span>
        <span class="lx-chip">{icon("grid", 14, "#B9A7FF")}{categories} of {len(CATEGORIES)} categories</span>
      </div>
    </div>
    """)


def dashboard_header(records, copies, categories, status_counts, updated_at):
    """
    Dashboard header: a plain-language summary sentence of the live inventory and a
    stock-health bar (share of titles in stock / low / out). Every number comes from SQLite.
    """
    in_stock, low, out = (status_counts["In Stock"], status_counts["Low Stock"],
                          status_counts["Out of Stock"])
    attention = low + out
    pct_ok = in_stock / records if records else 0
    segments = "".join(
        f'<span style="width:{count / records * 100:.2f}%;background:{STATUS_STYLES[name]["color"]}" '
        f'title="{name}: {count}"></span>'
        for name, count in (("In Stock", in_stock), ("Low Stock", low), ("Out of Stock", out))
        if records and count
    )
    legend = "".join(
        f'<span class="lx-health-key"><i style="background:{STATUS_STYLES[name]["color"]}"></i>'
        f'{name} <b>{count}</b></span>'
        for name, count in (("In Stock", in_stock), ("Low Stock", low), ("Out of Stock", out))
    )
    restock = (f'<b>{attention}</b> {"title needs" if attention == 1 else "titles need"} restocking.'
               if attention else "Every title is well stocked.")
    summary_html = (
        f'The library holds <b>{format_number(copies)} available copies</b> of '
        f'<b>{format_number(records)} {"title" if records == 1 else "titles"}</b> across '
        f'<b>{categories} of {len(CATEGORIES)}</b> categories. {restock}'
    )
    _html(f"""
    <div class="lx-hero lx-dash-hero">
      <div class="lx-dash-main">
        <div class="lx-eyebrow">{icon("activity", 14, "#B9A7FF")}ABC Engineering College Library</div>
        <div class="lx-hero-title" role="heading" aria-level="1">Library overview</div>
        <div class="lx-dash-summary">{summary_html}</div>
        <div class="lx-dash-updated">{icon("database", 13, "#8B93BD")}Live from library.db · calculated at {escape(updated_at)}</div>
      </div>
      <div class="lx-health">
        <div class="lx-health-label">Stock health</div>
        <div class="lx-health-num">{pct_ok:.0%}<small> of titles in stock</small></div>
        <div class="lx-health-bar">{segments}</div>
        <div class="lx-health-legend">{legend}</div>
      </div>
    </div>
    """)


def kpi_card(label, value, note, icon_name, accent="#8B5CF6", small=False, meter=None,
             featured=False):
    """KPI card. ``meter`` (0 to 1) adds a thin progress bar; ``featured`` highlights the card."""
    value_class = "lx-kpi-value sm" if small else "lx-kpi-value"
    card_class = "lx-card lx-kpi lx-kpi-featured" if featured else "lx-card lx-kpi"
    meter_html = ""
    if meter is not None:
        width = max(0.0, min(float(meter), 1.0)) * 100
        meter_html = f'<div class="lx-kpi-meter"><span style="width:{width:.0f}%;background:{accent}"></span></div>'
    _html(f"""
    <div class="{card_class}" style="--kpi-accent:{accent}">
      <div class="lx-kpi-top">
        <span class="lx-kpi-label">{escape(label)}</span>
        <span class="lx-kpi-icon" style="background:{accent}22;">{icon(icon_name, 18, accent)}</span>
      </div>
      <div>
        <div class="{value_class}" title="{escape(str(value))}">{escape(str(value))}</div>
        <div class="lx-kpi-note" title="{escape(note)}">{escape(note)}</div>
        {meter_html}
      </div>
    </div>
    """)


def section_title(title, subtitle="", icon_name="book"):
    sub = f'<div class="lx-section-sub">{escape(subtitle)}</div>' if subtitle else '<div style="height:10px"></div>'
    _html(f'<div class="lx-section-title">{icon(icon_name, 18, "#B9A7FF")}{escape(title)}</div>{sub}')


def category_badge(category):
    color = CATEGORY_COLORS.get(category, "#9AA2C4")
    return f'<span class="lx-cat"><i style="background:{color}"></i>{escape(category)}</span>'


def status_badge(copies):
    status = stock_status(copies)
    style = STATUS_STYLES[status]
    c = style["color"]
    return (
        f'<span class="lx-status" style="color:{c};background:{c}1A;border:1px solid {c}55;">'
        f'{icon(style["icon"], 12, c, 2.2)}{status}</span>'
    )


def most_available_card(books, total_copies=0, runner_up=None):
    """
    Highlight the highest-stock book, with context calculated from SQLite:
    its share of all copies and its lead over the next book. Ties are listed.
    """
    top = books[0]
    copies = top["available_copies"]
    share = copies / total_copies if total_copies else 0
    facts = [f'<span><b>{share:.0%}</b> of all available copies</span>']
    if len(books) > 1:
        others = ", ".join(escape(b["book_title"]) for b in books[1:])
        facts.append(f'<span>Tied with <b>{others}</b></span>')
    elif runner_up is not None:
        lead = copies - runner_up["available_copies"]
        facts.append(f'<span><b>{format_number(lead)}</b> more than the next book, '
                     f'{escape(runner_up["book_title"])}</span>')
    _html(f"""
    <div class="lx-feature">
      <div class="lx-feature-row">
        <div style="min-width:0;flex:1;">
          <div class="lx-eyebrow">{icon("award", 14, "#B9A7FF")}Most available book</div>
          <div class="lx-feature-title">{escape(top["book_title"])}</div>
          <div class="lx-feature-author">by {escape(top["author_name"])}</div>
          <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap;">{category_badge(top["category"])}{status_badge(copies)}</div>
        </div>
        <div class="lx-feature-figure">
          <div class="lx-feature-num">{format_number(copies)}</div>
          <div class="lx-kpi-note">copies available</div>
        </div>
      </div>
      <div class="lx-feature-share"><span style="width:{share * 100:.1f}%"></span></div>
      <div class="lx-feature-facts">{"".join(facts)}</div>
    </div>
    """)


def book_list(books, value_label="copies", ranked=False, show_status=False, compact=False,
              bars=False):
    """A compact, styled list of books. ``bars`` adds a bar relative to the largest value."""
    rows = []
    bar_max = max((b["available_copies"] for b in books), default=0)
    for i, b in enumerate(books, start=1):
        lead = f'<div class="lx-rank">{i}</div>' if ranked else f'<div class="lx-rank">#{b["book_id"]}</div>'
        # Category is shown as a coloured dot in the sub-line; only stock lists get a pill.
        badge = status_badge(b["available_copies"]) if show_status and not compact else ""
        dot = CATEGORY_COLORS.get(b["category"], "#9AA2C4")
        sub_cat = "" if badge else (
            f'<span class="lx-sep"></span><i class="lx-dot-sm" style="background:{dot}"></i>{escape(b["category"])}'
        )
        rows.append(f"""
        <div class="lx-row">
          {lead}
          <div class="lx-row-main">
            <div class="lx-row-title" title="{escape(b["book_title"])}">{escape(b["book_title"])}</div>
            <div class="lx-row-sub">{escape(b["author_name"])}{sub_cat}</div>
            {_row_bar(b["available_copies"], bar_max, dot) if bars else ""}
          </div>
          {f"<div>{badge}</div>" if badge else ""}
          <div class="lx-row-val">{format_number(b["available_copies"])}<small>{escape(value_label)}</small></div>
        </div>
        """)
    list_class = "lx-list lx-list-bars" if bars else "lx-list"
    _html(f'<div class="lx-card"><div class="{list_class}">{"".join(rows)}</div></div>')


def _row_bar(value, maximum, color):
    width = (value / maximum * 100) if maximum else 0
    return (f'<div class="lx-row-bar"><span style="width:{width:.1f}%;background:{color}"></span></div>')


def _copies_cell(copies, max_copies, track=72):
    pct = 0 if max_copies <= 0 else max(min(copies / max_copies * 100, 100), 0)
    return (
        f'<div class="lx-bar"><div class="lx-bar-track" style="width:{track}px;flex-basis:{track}px">'
        f'<div class="lx-bar-fill" style="width:{pct:.0f}%"></div></div>'
        f'<span class="lx-bar-num">{format_number(copies)}</span></div>'
    )


def books_table(books, max_height=640):
    """Styled inventory table with category indicators and calculated stock status."""
    max_copies = max((b["available_copies"] for b in books), default=0)
    rows = "".join(
        f"<tr>"
        f'<td class="lx-id">{b["book_id"]}</td>'
        f'<td class="lx-strong">{escape(b["book_title"])}</td>'
        f'<td class="lx-muted lx-nowrap">{escape(b["author_name"])}</td>'
        f'<td class="lx-nowrap"><i class="lx-dot-sm" style="background:{CATEGORY_COLORS.get(b["category"], "#9AA2C4")}">'
        f'</i>{escape(b["category"])}</td>'
        f'<td class="num">{_copies_cell(b["available_copies"], max_copies, track=44)}</td>'
        f"<td>{status_badge(b['available_copies'])}</td>"
        f"</tr>"
        for b in books
    )
    _html(f"""
    <div class="lx-table-wrap" style="max-height:{max_height}px">
      <table class="lx-table lx-books">
        <colgroup><col style="width:64px"><col><col style="width:150px"><col style="width:168px">
        <col style="width:118px"><col style="width:120px"></colgroup>
        <thead><tr><th>Book ID</th><th>Book Title</th><th>Author Name</th><th>Category</th>
        <th class="num">Available Copies</th><th>Stock Status</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
    """)


def category_table(summary_with_pct):
    """Category summary: records, copies and share of total copies."""
    rows = "".join(
        f"<tr>"
        f'<td class="lx-nowrap"><i class="lx-dot-sm" style="background:{CATEGORY_COLORS.get(r["category"], "#9AA2C4")}">'
        f'</i>{escape(r["category"])}</td>'
        f'<td class="num">{format_number(r["book_records"])}</td>'
        f'<td class="num lx-strong">{format_number(r["total_copies"])}</td>'
        f'<td class="num"><div class="lx-bar"><div class="lx-bar-track"><div class="lx-bar-fill" '
        f'style="width:{r["percentage"]:.0f}%"></div></div><span class="lx-bar-num">{r["percentage"]:.1f}%</span></div></td>'
        f"</tr>"
        for r in summary_with_pct
    )
    total_records = sum(r["book_records"] for r in summary_with_pct)
    total_copies = sum(r["total_copies"] for r in summary_with_pct)
    rows += (
        f'<tr style="background:rgba(139,92,246,0.06)"><td class="lx-strong">Total</td>'
        f'<td class="num lx-strong">{format_number(total_records)}</td>'
        f'<td class="num lx-strong">{format_number(total_copies)}</td>'
        f'<td class="num lx-muted">{"100.0%" if total_copies else "0.0%"}</td></tr>'
    )
    _html(f"""
    <div class="lx-table-wrap">
      <table class="lx-table" style="min-width:520px">
        <thead><tr><th>Category</th><th class="num">Book Records</th><th class="num">Total Available Copies</th>
        <th class="num">Share of Copies</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
    """)


def category_legend(summary_with_pct):
    """Legend for the donut chart: colour, category, titles, copies and share."""
    head = ('<div class="lx-legend-row lx-legend-head"><span>Category</span><span>Titles</span>'
            '<span>Copies</span><span>Share</span></div>')
    rows = "".join(
        f'<div class="lx-legend-row"><span class="lx-legend-name"><i class="lx-dot-sm" '
        f'style="background:{CATEGORY_COLORS.get(r["category"], "#9AA2C4")}"></i>{escape(r["category"])}</span>'
        f'<span class="lx-legend-pct">{format_number(r["book_records"])}</span>'
        f'<span class="lx-legend-val">{format_number(r["total_copies"])}</span>'
        f'<span class="lx-legend-pct">{r["percentage"]:.1f}%</span></div>'
        for r in sorted(summary_with_pct, key=lambda r: CATEGORIES.index(r["category"]))
    )
    _html(f'<div class="lx-legend">{head}{rows}</div>')


def insight_line(text_html, icon_name="activity"):
    """One-sentence takeaway shown above a chart. Text must already be escaped."""
    _html(f'<div class="lx-insight">{icon(icon_name, 15, "#B9A7FF")}<span>{text_html}</span></div>')


def simple_table(columns, rows):
    """Plain styled table for small lists of text values (values are escaped here)."""
    head = "".join(f"<th>{escape(c)}</th>" for c in columns)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in row) + "</tr>" for row in rows)
    _html(f'<div class="lx-table-wrap"><table class="lx-table" style="min-width:420px">'
          f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>")


def tips_card(title, items):
    """A small card with a checklist of guidance items (plain text, escaped)."""
    lis = "".join(f'<li>{icon("check", 15, "#8B9BFF", 2)}<span>{escape(t)}</span></li>' for t in items)
    _html(f'<div class="lx-card lx-tips"><div class="lx-tips-title">{escape(title)}</div><ul>{lis}</ul></div>')


def empty_state(title, text, icon_name="inbox"):
    _html(f"""
    <div class="lx-empty">
      <div class="lx-empty-icon">{icon(icon_name, 24, "#B9A7FF")}</div>
      <div class="lx-empty-title">{escape(title)}</div>
      <div class="lx-empty-text">{escape(text)}</div>
    </div>
    """)


def notice(kind, title, text=""):
    """Styled success / error / warning / info banner."""
    icons = {"success": ("check", "#22C55E"), "error": ("x", "#EF6B6B"),
             "warning": ("alert", "#F2A600"), "info": ("activity", "#60A5FA")}
    name, color = icons.get(kind, icons["info"])
    body = f'<div class="lx-notice-text">{escape(text)}</div>' if text else ""
    _html(f"""
    <div class="lx-notice {kind}" role="status">
      <div style="margin-top:1px">{icon(name, 20, color, 2)}</div>
      <div><div class="lx-notice-title">{escape(title)}</div>{body}</div>
    </div>
    """)


def kv_grid(items):
    """items: list of (label, value_html). Values must already be escaped."""
    cells = "".join(
        f'<div class="lx-kv-item"><div class="lx-kv-label">{escape(label)}</div>'
        f'<div class="lx-kv-value">{value}</div></div>'
        for label, value in items
    )
    _html(f'<div class="lx-kv">{cells}</div>')


def low_stock_caption():
    return f"App-defined threshold: 1–{LOW_STOCK_THRESHOLD} copies = Low Stock · 0 = Out of Stock"
