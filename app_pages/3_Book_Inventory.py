"""Book Inventory - Feature 2. Search, filter, sort and export real database records."""

import streamlit as st

import database as db
from utils import ui
from utils.helpers import books_to_csv_bytes, format_number, stock_status

ui.page_header("Catalogue", "Book inventory",
               "Every record in library.db. Search and filters run as SQL queries on the database.",
               "table")

all_books = db.get_all_books()

if not all_books:
    ui.empty_state("No books in the library yet",
                   "Once you add books they will appear here with search, filters and CSV export.",
                   "inbox")
    st.page_link("app_pages/2_Add_Book.py", label="Add your first book", icon=":material/add_circle:")
    st.stop()

# ---------------- Filters ----------------
with st.container(border=True):
    f1, f2, f3, f4 = st.columns([1.2, 1.2, 1.3, 1])
    title_q = f1.text_input("Search by title", placeholder="Any part of the title",
                            icon=":material/search:")
    author_q = f2.text_input("Search by author", placeholder="Any part of the name",
                             icon=":material/person:")
    cats = f3.multiselect("Category", db.CATEGORIES, placeholder="All categories")
    sort_by = f4.selectbox("Sort by", list(db.SORT_OPTIONS))
    status_filter = st.segmented_control(
        "Stock status", ["In Stock", "Low Stock", "Out of Stock"],
        selection_mode="multi", default=None,
        help=ui.low_stock_caption(),
    )

books = db.search_books(title_q, author_q, cats, sort_by)
# Stock status is a calculated label, so this one filter is applied after the SQL query.
df_records = [b for b in books if not status_filter or stock_status(b["available_copies"]) in status_filter]

# ---------------- Result summary ----------------
matching_copies = sum(b["available_copies"] for b in df_records)
s1, s2, s3 = st.columns([1, 1, 2])
with s1:
    ui.kpi_card("Matching records", format_number(len(df_records)),
                f"of {format_number(len(all_books))} total records", "search", "#8B5CF6",
                meter=len(df_records) / len(all_books))
with s2:
    ui.kpi_card("Copies in results", format_number(matching_copies),
                "SUM of available_copies", "layers", "#3B82F6")
with s3:
    ui.section_title("Export", "CSV files open directly in Microsoft Excel.", "file")
    e1, e2 = st.columns(2)
    e1.download_button("Full inventory (CSV)", data=books_to_csv_bytes(all_books),
                       file_name="librix_inventory.csv", mime="text/csv",
                       icon=":material/download:", on_click="ignore", width="stretch")
    e2.download_button("Filtered results (CSV)", data=books_to_csv_bytes(df_records),
                       file_name="librix_filtered_books.csv", mime="text/csv",
                       icon=":material/filter_alt:", on_click="ignore", width="stretch",
                       disabled=not df_records)

# ---------------- Table ----------------
if not df_records:
    ui.empty_state("No books match these filters",
                   "Try a shorter search term or clear the category and stock filters.", "search")
else:
    ui.books_table(df_records)
    st.caption("Stock Status is calculated for display only and is not stored in the database. "
               + ui.low_stock_caption())
