"""Book Inventory - Feature 2. Search, filter, sort and export real database records."""

import streamlit as st

import database as db
from utils import ui
from html import escape

from utils.helpers import books_to_csv_bytes, format_number, stock_status

ui.page_header("Catalogue", "Book inventory",
               "Every record in library.db. Search and filters run as SQL queries on the database.",
               "table")

# Widget keys of the remove section carry this counter, so a fresh, empty section
# appears after each removal and an old button click can never be replayed.
st.session_state.setdefault("remove_form_id", 0)
# Form instances that have already removed a book (each can remove only once).
st.session_state.setdefault("removed_form_ids", set())


def _remove_selected_book(form_id, book):
    """Button callback. Runs before the page reruns, so every figure is re-read afterwards."""
    if form_id in st.session_state["removed_form_ids"]:
        return  # a repeated click on the same form: the book was already removed
    if not st.session_state.get(f"remove_confirm_{form_id}"):
        return  # the confirmation box was not ticked
    try:
        removed = db.remove_book(book["book_id"])
    except (ValueError, db.LibraryDatabaseError) as exc:
        st.session_state["remove_book_flash"] = ("error", "The book could not be removed", str(exc))
        return
    if removed:
        st.session_state["removed_form_ids"].add(form_id)
        st.session_state["remove_form_id"] += 1  # fresh, empty remove section
        st.session_state["remove_book_flash"] = (
            "success", "Book removed",
            f"“{book['book_title']}” (Book ID {book['book_id']}) was permanently removed from library.db.",
        )
    else:
        st.session_state["remove_form_id"] += 1
        st.session_state["remove_book_flash"] = (
            "warning", "This book is no longer in the library",
            f"Book ID {book['book_id']} was already removed, so nothing was changed.",
        )


# Result of a removal made on the previous run.
remove_flash = st.session_state.pop("remove_book_flash", None)
if remove_flash and remove_flash[0] == "success":
    st.toast("Book removed from library.db", icon=":material/delete:")

all_books = db.get_all_books()

if remove_flash and not all_books:
    ui.notice(*remove_flash)  # the last book was removed, so the remove section is not shown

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

# ---------------- Remove a book ----------------
st.write("")
with st.container(border=True):
    ui.section_title("Remove a book",
                     "Delete a record that was entered by mistake or is no longer held.", "trash")
    if remove_flash:
        ui.notice(*remove_flash)  # shown here, next to the controls the librarian just used
    remove_id = st.session_state["remove_form_id"]
    books_by_id = {b["book_id"]: b for b in all_books}
    selected_id = st.selectbox(
        "ID · Title · Author", list(books_by_id), index=None,
        format_func=lambda i: f"{i} · {books_by_id[i]['book_title']} · {books_by_id[i]['author_name']}",
        placeholder="Choose the book to remove", key=f"remove_select_{remove_id}",
    )
    if selected_id is not None:
        book = books_by_id[selected_id]
        ui.kv_grid([
            ("Book ID", str(book["book_id"])),
            ("Title", escape(book["book_title"])),
            ("Author", escape(book["author_name"])),
            ("Category", ui.category_badge(book["category"])),
        ])
        ui.notice("warning", "Removal is permanent",
                  f"{format_number(book['available_copies'])} available copies will be removed "
                  "from every total. This cannot be undone.")
        confirmed = st.checkbox("I understand that this book will be permanently removed",
                                key=f"remove_confirm_{remove_id}")
        st.button("Remove book", icon=":material/delete:", type="primary",
                  disabled=not confirmed, key=f"remove_button_{remove_id}",
                  on_click=_remove_selected_book, args=(remove_id, book))
