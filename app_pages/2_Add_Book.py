"""Add Book - Feature 1. Validates input and stores the record in SQLite."""

import streamlit as st

import database as db
from utils import ui
from utils.helpers import format_number

ui.page_header("Catalogue", "Add a new book",
               "Record a new title in the library. Every entry is saved directly to library.db.",
               "plus")

# A counter in the form key gives us a brand-new, empty form after each successful save.
st.session_state.setdefault("add_form_id", 0)
# Form instances that have already been saved. A form can be saved only once, so a
# double-click or a repeated submit event can never insert the same entry twice.
st.session_state.setdefault("saved_form_ids", set())

# Show the result of the previous submission (kept across the rerun that clears the form).
flash = st.session_state.pop("add_book_flash", None)
if flash:
    ui.notice("success", flash["title"], flash["text"])
    st.toast("Book saved to library.db", icon=":material/check_circle:")

form_col, side_col = st.columns([1.6, 1], gap="large")

with form_col:
    form_id = st.session_state["add_form_id"]
    with st.form(key=f"add_book_form_{form_id}", clear_on_submit=False):
        ui.section_title("Book details", "All fields are required.", "book")
        title = st.text_input("Book title", max_chars=db.MAX_TEXT_LENGTH,
                              placeholder="e.g. Python Crash Course")
        author = st.text_input("Author name", max_chars=db.MAX_TEXT_LENGTH,
                               placeholder="e.g. Eric Matthes")
        c1, c2 = st.columns(2)
        with c1:
            category = st.selectbox("Category", db.CATEGORIES, index=None,
                                    placeholder="Select a category")
        with c2:
            copies = st.number_input("Available copies", min_value=0, max_value=db.MAX_COPIES,
                                     value=1, step=1, format="%d",
                                     help="Whole number, zero or more.")
        allow_duplicate = st.checkbox(
            "Save as a separate record (another edition)",
            help="Tick this only if the same title, author and category already exist and you "
                 "deliberately want to track this copy as its own record.",
        )
        submitted = st.form_submit_button("Save book to library", icon=":material/save:",
                                          type="primary", width="stretch")

    if submitted and form_id in st.session_state["saved_form_ids"]:
        ui.notice("info", "This entry was already saved", "Fill in the form again to add another book.")
    elif submitted:
        try:
            new_id = db.add_book(title, author, category, copies,
                                 allow_duplicate=allow_duplicate)
        except ValueError as exc:
            ui.notice("error", "Please check the form", str(exc))
        except db.DuplicateBookError as exc:
            ui.notice("warning", "This book is already in the library", str(exc) +
                      " Update your entry, or tick the separate-record option if this is another edition.")
        except db.LibraryDatabaseError as exc:
            ui.notice("error", "The book could not be saved", str(exc))
        else:
            st.session_state["add_book_flash"] = {
                "title": "Book added successfully",
                "text": f"“{title.strip()}” by {author.strip()} was saved as Book ID {new_id} "
                        f"with {format_number(copies)} copies in {category}.",
            }
            st.session_state["saved_form_ids"].add(form_id)
            st.session_state["add_form_id"] += 1  # fresh, empty form on the next run
            st.rerun()

    ui.tips_card("Before you save", [
        "Title and author cannot be blank; extra spaces are removed automatically.",
        "Choose one of the six library categories.",
        "Available copies must be a whole number, zero or more.",
        "The same title, author and category is treated as a duplicate (letter case is ignored).",
    ])

with side_col:
    ui.section_title("Live inventory", "Updates as soon as a book is saved", "activity")
    ui.kpi_card("Available copies", format_number(db.get_total_copies()),
                "SUM of available_copies", "layers", "#8B5CF6")
    ui.kpi_card("Book records", format_number(db.get_total_records()),
                "Unique rows · COUNT(*)", "book", "#3B82F6")
    recent = db.get_recent_books(3)
    if recent:
        ui.section_title("Last added", "", "clock")
        ui.book_list(recent, compact=True)
