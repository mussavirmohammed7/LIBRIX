"""
app.py - LIBRIX entry point.

Run with:  streamlit run app.py

This file configures the page, applies the theme, makes sure library.db and
the books table exist, draws the sidebar and then runs the selected page.
"""

from pathlib import Path

import streamlit as st

import database as db
from utils import ui

st.set_page_config(
    page_title="LIBRIX · Smart Library Management System",
    page_icon=str(Path(__file__).parent / "assets" / "logo.png"),
    layout="wide",
    initial_sidebar_state="expanded",
)

ui.apply_theme()

# Create library.db and the books table automatically on every start (safe to repeat).
db_ready = True
try:
    db.init_db()
except db.LibraryDatabaseError as exc:
    db_ready = False
    ui.notice("error", "The library database could not be opened.", str(exc))

PAGES = [
    st.Page("app_pages/1_Dashboard.py", title="Dashboard", icon=":material/space_dashboard:", default=True),
    st.Page("app_pages/2_Add_Book.py", title="Add Book", icon=":material/add_circle:"),
    st.Page("app_pages/3_Book_Inventory.py", title="Book Inventory", icon=":material/menu_book:"),
    st.Page("app_pages/4_Analytics.py", title="Analytics", icon=":material/insights:"),
    st.Page("app_pages/5_Database_Status.py", title="Database Status", icon=":material/database:"),
]

# The navigation menu is drawn by us (below the logo) instead of Streamlit's default.
current_page = st.navigation(PAGES, position="hidden")

with st.sidebar:
    ui.sidebar_brand()
    for page in PAGES:
        st.page_link(page)

    records, copies = 0, 0
    if db_ready:
        try:
            records = db.get_total_records()
            copies = db.get_total_copies()
        except db.LibraryDatabaseError:
            db_ready = False
    ui.sidebar_status(db_ready, records, copies)

if db_ready:
    try:
        current_page.run()
    except db.LibraryDatabaseError as exc:
        # e.g. the file is locked by another program: show a message instead of a crash
        ui.notice("error", "LIBRIX could not read the library database.",
                  f"{exc} Close any other program using library.db and refresh the page.")
else:
    ui.empty_state(
        "Database unavailable",
        "LIBRIX could not open library.db. Check that the project folder is not read-only "
        "and that the file is not open in another program, then refresh the page.",
        "database",
    )
