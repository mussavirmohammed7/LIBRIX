"""Analytics - Feature 5 (category summary) plus inventory insights."""

import streamlit as st

import database as db
from utils import charts, ui
from utils.helpers import add_percentages, format_number, highest_and_lowest_category

ui.page_header("Insights", "Inventory analytics",
               "Category-wise distribution and stock insights, calculated with SQL GROUP BY on library.db.",
               "pie")

summary = db.get_category_summary()

if not summary:
    ui.empty_state("No data to analyse yet",
                   "Analytics appear automatically once the library has at least one book.", "pie")
    st.page_link("app_pages/2_Add_Book.py", label="Add a book", icon=":material/add_circle:")
    st.stop()

total_copies = db.get_total_copies()
total_records = db.get_total_records()
summary_pct = add_percentages(summary)
highest, lowest = highest_and_lowest_category(summary)

# ---------------- Insight cards ----------------
k1, k2, k3, k4 = st.columns(4)
with k1:
    ui.kpi_card("Available copies", format_number(total_copies),
                f"Across {format_number(total_records)} book records", "layers", "#8B5CF6")
with k2:
    if highest:
        share = highest["total_copies"] / total_copies if total_copies else 0
        ui.kpi_card("Highest stock", highest["category"],
                    f"{format_number(highest['total_copies'])} copies · {share:.0%} of total",
                    "trending", "#00A888", small=True, meter=share)
    else:
        ui.kpi_card("Highest stock", "—", "No copies available yet", "trending", "#00A888", small=True)
with k3:
    if lowest:
        low_share = lowest["total_copies"] / total_copies if total_copies else 0
        ui.kpi_card("Lowest stock", lowest["category"],
                    f"{format_number(lowest['total_copies'])} copies · {low_share:.0%} of total",
                    "trending_down", "#F2A600", small=True, meter=low_share)
    else:
        ui.kpi_card("Lowest stock", "—", "No stocked categories yet", "trending_down",
                    "#F2A600", small=True)
with k4:
    avg = total_copies / total_records if total_records else 0
    ui.kpi_card("Avg. copies / record", f"{avg:.1f}",
                "Total copies ÷ book records", "hash", "#3B82F6")

st.caption("Lowest stock considers only categories with at least one available copy.")

if total_copies == 0:
    ui.notice("info", "All recorded books currently have zero copies",
              "Percentages are shown as 0% until copies are available.")

# ---------------- Charts ----------------
c1, c2 = st.columns([1.25, 1], gap="large")
with c1:
    ui.section_title("Available copies by category", "Hover a bar to see the number of book records", "grid")
    with st.container(border=True):
        st.plotly_chart(charts.category_bar(summary), config=charts.PLOTLY_CONFIG)
with c2:
    ui.section_title("Share of total copies", "Percentage contribution of each category", "pie")
    with st.container(border=True):
        if total_copies > 0:
            st.plotly_chart(charts.category_donut(summary, height=220), config=charts.PLOTLY_CONFIG)
            ui.category_legend(summary_pct)
        else:
            ui.empty_state("No copies to chart", "Every recorded book has zero copies.", "pie")

# ---------------- Category summary table ----------------
ui.section_title("Category summary", "SELECT category, COUNT(*), SUM(available_copies) … GROUP BY category",
                 "table")
ui.category_table(summary_pct)
missing = [c for c in db.CATEGORIES if c not in {r["category"] for r in summary}]
if missing:
    st.caption("Categories with no books yet: " + ", ".join(missing) + ".")

st.write("")

# ---------------- Top books + stock status ----------------
c1, c2 = st.columns([1.25, 1], gap="large")
with c1:
    ui.section_title("Top 5 books by available copies", "ORDER BY available_copies DESC LIMIT 5", "award")
    with st.container(border=True):
        st.plotly_chart(charts.top_books_bar(db.get_top_books(5)), config=charts.PLOTLY_CONFIG)
with c2:
    ui.section_title("Stock status", "Book records per calculated status", "alert")
    with st.container(border=True):
        st.plotly_chart(charts.stock_status_bar(db.get_stock_status_counts()),
                        config=charts.PLOTLY_CONFIG)
    st.caption(ui.low_stock_caption())
