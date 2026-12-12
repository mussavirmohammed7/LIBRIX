"""Database Status - shows that library.db exists, is connected and holds the books table."""

import streamlit as st

import database as db
from seed_data import SAMPLE_BOOKS, seed_sample_data
from utils import ui
from utils.helpers import format_number

ui.page_header("System", "Database status",
               "Health of the local SQLite database that stores every LIBRIX record.", "database")

flash = st.session_state.pop("seed_flash", None)
if flash:
    ui.notice("success", flash, "Open the Dashboard to see the updated statistics.")

status = db.get_database_status()


def _state(ok, yes, no):
    color = "#22C55E" if ok else "#EF6B6B"
    return f'<span class="lx-dot" style="background:{color}"></span>{yes if ok else no}'


if status["connected"] and status["table_exists"]:
    ui.notice("success", "SQLite database is ready",
              f"{status['database_name']} is connected and the '{status['table_name']}' table exists.")
else:
    ui.notice("error", "Database problem", status["error"] or "The books table was not found.")

ui.kv_grid([
    ("Database name", status["database_name"]),
    ("Connection status", _state(status["connected"], "Connected", "Not connected")),
    ("Table name", status["table_name"]),
    ("Table status", _state(status["table_exists"], "Created", "Missing")),
    ("Number of records", format_number(status["record_count"])),
    ("Total available copies", format_number(status["total_copies"])),
    ("Database file size", f"{status['file_size_kb']:,} KB"),
    ("SQLite version", status["sqlite_version"]),
])

st.write("")
left, right = st.columns([1.2, 1], gap="large")
with left:
    ui.section_title("Table structure", "Columns reported by PRAGMA table_info(books)", "table")
    if status["columns"]:
        ui.simple_table(["Column", "Type", "Not Null", "Primary Key"],
                        [list(c.values()) for c in status["columns"]])

with right:
    ui.section_title("Demonstration data", "Optional sample catalogue for presentations", "layers")
    with st.container(border=True):
        if status["record_count"] == 0:
            st.markdown(
                f"The library is empty. Load **{len(SAMPLE_BOOKS)} sample books** across all six "
                "categories to explore the dashboard and analytics."
            )
            if st.button("Load sample books", type="primary", icon=":material/library_add:",
                         width="stretch"):
                inserted = seed_sample_data()
                st.session_state["seed_flash"] = f"Added {inserted} sample books to library.db."
                st.rerun()
        else:
            st.markdown(
                "Sample data can only be loaded into an **empty** library, so it never creates "
                "duplicate records."
            )
            st.button("Load sample books", disabled=True, icon=":material/library_add:",
                      width="stretch", help="Available only when the books table is empty.")
        st.caption("To start again with an empty database, stop the app and delete library.db. "
                   "See README.md for the exact PowerShell command.")

st.write("")
ui.section_title("Schema definition", "The CREATE TABLE statement LIBRIX runs at start-up", "file")
st.code(db.CREATE_TABLE_SQL.strip(), language="sql", wrap_lines=True)
