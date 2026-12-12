"""
charts.py - Plotly figures styled to match the LIBRIX dark theme.
Every chart receives data that was just queried from SQLite.
"""

import plotly.graph_objects as go

from database import CATEGORIES
from utils.ui import CATEGORY_COLORS, COLORS, STATUS_STYLES

FONT = "Inter, Segoe UI, system-ui, sans-serif"


def _base_layout(fig, height=340, show_legend=False):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=COLORS["muted"], size=12),
        margin=dict(l=8, r=8, t=10, b=8),
        showlegend=show_legend,
        hoverlabel=dict(bgcolor="#1B2348", bordercolor="#3A4380",
                        font=dict(family=FONT, color=COLORS["text"], size=12)),
        bargap=0.35,
    )
    fig.update_xaxes(gridcolor="rgba(148,156,255,0.08)", zeroline=False,
                     linecolor="rgba(148,156,255,0.15)", tickfont=dict(color=COLORS["muted"]))
    fig.update_yaxes(gridcolor="rgba(148,156,255,0.08)", zeroline=False,
                     linecolor="rgba(148,156,255,0.15)", tickfont=dict(color=COLORS["muted"]))
    return fig


def _in_category_order(summary):
    """Keep categories in one fixed order so colours and positions stay consistent."""
    order = {c: i for i, c in enumerate(CATEGORIES)}
    return sorted(summary, key=lambda r: order.get(r["category"], 99))


def category_donut(summary, height=300):
    """Share of total available copies by category. The legend is drawn in HTML beside it."""
    rows = [r for r in _in_category_order(summary) if r["total_copies"] > 0]
    total = sum(r["total_copies"] for r in rows)
    fig = go.Figure(go.Pie(
        labels=[r["category"] for r in rows],
        values=[r["total_copies"] for r in rows],
        customdata=[r["book_records"] for r in rows],
        hole=0.68,
        sort=False,
        direction="clockwise",
        marker=dict(colors=[CATEGORY_COLORS[r["category"]] for r in rows],
                    line=dict(color=COLORS["surface"], width=3)),
        textinfo="none",
        hovertemplate="<b>%{label}</b><br>%{value:,} copies (%{percent})"
                      "<br>%{customdata:,} book records<extra></extra>",
    ))
    fig.add_annotation(text=f"<b>{total:,}</b>", showarrow=False, y=0.55,
                       font=dict(size=30, color="#FFFFFF", family=FONT))
    fig.add_annotation(text="total copies", showarrow=False, y=0.42,
                       font=dict(size=12, color=COLORS["muted"], family=FONT))
    _base_layout(fig, height)
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
    return fig


def category_bar(summary, height=380):
    """Total available copies per category as horizontal bars (labels stay readable)."""
    rows = list(reversed(_in_category_order(summary)))  # first category at the top
    fig = go.Figure(go.Bar(
        y=[r["category"] for r in rows],
        x=[r["total_copies"] for r in rows],
        orientation="h",
        customdata=[r["book_records"] for r in rows],
        marker=dict(color=[CATEGORY_COLORS[r["category"]] for r in rows], cornerradius=4),
        text=[f"{r['total_copies']:,}" for r in rows],
        textposition="outside",
        textfont=dict(color=COLORS["text"], size=12),
        cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>%{x:,} copies · %{customdata:,} book records<extra></extra>",
    ))
    _base_layout(fig, height)
    fig.update_xaxes(title=dict(text="Available copies", font=dict(size=11)), rangemode="tozero")
    fig.update_yaxes(showgrid=False, tickfont=dict(color=COLORS["text"], size=12), ticksuffix="  ")
    fig.update_layout(margin=dict(l=8, r=36, t=10, b=8), bargap=0.42)
    return fig


def top_books_bar(books, height=320):
    """Horizontal bars: the most stocked books (single series, one colour)."""
    rows = list(reversed(books))  # largest at the top
    labels = [b["book_title"] if len(b["book_title"]) <= 34 else b["book_title"][:32] + "…" for b in rows]
    fig = go.Figure(go.Bar(
        y=labels,
        x=[b["available_copies"] for b in rows],
        orientation="h",
        customdata=[[b["book_title"], b["author_name"], b["category"]] for b in rows],
        marker=dict(color=COLORS["violet_soft"], cornerradius=4),
        text=[f"{b['available_copies']:,}" for b in rows],
        textposition="outside",
        textfont=dict(color=COLORS["text"], size=12),
        cliponaxis=False,
        hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]} · %{customdata[2]}"
                      "<br>%{x:,} copies<extra></extra>",
    ))
    _base_layout(fig, height)
    fig.update_xaxes(title=dict(text="Available copies", font=dict(size=11)), rangemode="tozero")
    fig.update_yaxes(showgrid=False, tickfont=dict(color=COLORS["text"], size=12), ticksuffix="  ")
    fig.update_layout(margin=dict(l=8, r=40, t=10, b=8), bargap=0.45)
    return fig


def stock_status_bar(status_counts, height=320):
    """Number of records in each calculated stock status."""
    order = ["In Stock", "Low Stock", "Out of Stock"]
    fig = go.Figure(go.Bar(
        x=order,
        y=[status_counts.get(s, 0) for s in order],
        marker=dict(color=[STATUS_STYLES[s]["color"] for s in order], cornerradius=4),
        text=[str(status_counts.get(s, 0)) for s in order],
        textposition="outside",
        textfont=dict(color=COLORS["text"], size=12),
        cliponaxis=False,
        hovertemplate="<b>%{x}</b><br>%{y} book records<extra></extra>",
    ))
    _base_layout(fig, height)
    fig.update_yaxes(rangemode="tozero", dtick=None)
    fig.update_xaxes(showgrid=False, tickfont=dict(color=COLORS["text"]))
    fig.update_layout(margin=dict(l=8, r=8, t=28, b=8), bargap=0.5)
    return fig


PLOTLY_CONFIG = {"displayModeBar": False, "responsive": True}
