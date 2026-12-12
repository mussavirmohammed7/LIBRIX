"""
Dashboard - live overview of the library.

Every figure on this page is calculated from library.db each time the page runs.
Reading order (most important first):
  1. Header: one-sentence summary of the inventory + stock health
  2. Four statistics cards (total copies is highlighted)
  3. Most available book | category distribution
  4. Top five books | recent additions | low-stock overview
"""

from datetime import datetime
from html import escape

import streamlit as st

import database as db
from utils import charts, ui
from utils.helpers import add_percentages, format_number, highest_and_lowest_category

# ---------------- Data (all from SQLite) ----------------
total_copies = db.get_total_copies()            # Feature 3: SUM(available_copies)
total_records = db.get_total_records()          # COUNT(*)
category_count = db.get_category_count()        # COUNT(DISTINCT category)
most_available = db.get_most_available_books()  # Feature 4 (all tied books)
summary = db.get_category_summary()             # Feature 5: GROUP BY category
status_counts = db.get_stock_status_counts()

if total_records == 0:
    ui.hero(total_records, total_copies, category_count)
    ui.empty_state(
        "Your library is empty",
        "Add your first book to start tracking inventory, or load the sample catalogue "
        "from the Database Status page for a demonstration.",
        "inbox",
    )
    c1, c2, _ = st.columns([1, 1, 3])
    c1.page_link("app_pages/2_Add_Book.py", label="Add a book", icon=":material/add_circle:")
    c2.page_link("app_pages/5_Database_Status.py", label="Database Status", icon=":material/database:")
    st.stop()

top_books = db.get_top_books(6)
attention = status_counts["Low Stock"] + status_counts["Out of Stock"]

# ---------------- 1. Header ----------------
ui.dashboard_header(total_records, total_copies, category_count, status_counts,
                    datetime.now().strftime("%H:%M"))

# ---------------- 2. Statistics cards ----------------
k1, k2, k3, k4 = st.columns(4)
with k1:
    ui.kpi_card("Total copies", format_number(total_copies),
                "Sum of all available copies", "layers", "#8B5CF6", featured=True)
with k2:
    ui.kpi_card("Book titles", format_number(total_records),
                "Unique records in library.db", "book", "#3B82F6")
with k3:
    ui.kpi_card("Categories covered", f"{category_count} of {len(db.CATEGORIES)}",
                "Subjects that have books", "grid", "#00A888",
                meter=category_count / len(db.CATEGORIES))
with k4:
    ui.kpi_card("Need restocking", format_number(attention),
                f"{status_counts['Out of Stock']} out · {status_counts['Low Stock']} low (1–5 copies)",
                "alert", "#F2A600", meter=attention / total_records)

# ---------------- 3. Most available book + category distribution ----------------
left, right = st.columns([1.1, 1], gap="large")
with left:
    # The next book that is not tied with the top one, for the "lead" figure
    top_ids = {b["book_id"] for b in most_available}
    runner_up = next((b for b in top_books if b["book_id"] not in top_ids), None)
    ui.most_available_card(most_available, total_copies, runner_up)

    ui.section_title("Top 5 most stocked books", "Bars compare each book with the highest stock",
                     "trending")
    ui.book_list(top_books[:5], ranked=True, bars=True)

with right:
    ui.section_title("Category distribution", "How the available copies are spread across subjects",
                     "pie")
    with st.container(border=True):
        largest, _ = highest_and_lowest_category(summary)
        if largest and total_copies:
            share = largest["total_copies"] / total_copies
            ui.insight_line(f"<b>{escape(largest['category'])}</b> holds the most copies: "
                            f"<b>{share:.0%}</b> of the library.", "trending")
        if total_copies:
            st.plotly_chart(charts.category_donut(summary, height=300), config=charts.PLOTLY_CONFIG)
        ui.category_legend(add_percentages(summary))

st.write("")

# ---------------- 4. Recent additions + low stock ----------------
left, right = st.columns(2, gap="large")
with left:
    ui.section_title("Recently added", "Newest records first (highest Book ID)", "clock")
    ui.book_list(db.get_recent_books(5))
with right:
    low = db.get_low_stock_books()
    ui.section_title("Low-stock overview", ui.low_stock_caption(), "alert")
    if low:
        ui.book_list(low[:5], show_status=True)
        if len(low) > 5:
            st.caption(f"Showing the 5 lowest of {len(low)} books.")
        st.page_link("app_pages/3_Book_Inventory.py", label="Open Book Inventory",
                     icon=":material/menu_book:")
    else:
        ui.empty_state("Everything is well stocked",
                       f"No books have {db.LOW_STOCK_THRESHOLD} or fewer copies.", "check")
