"""
Tests for database.py, seed_data.py and utils/helpers.py.

Every test uses a temporary database file created by pytest's ``tmp_path``
fixture, so the real library.db is never opened, changed or deleted.

Run from the LIBRIX folder:
    python -m pytest -v
"""

import sqlite3

import pytest

import database as db
from seed_data import SAMPLE_BOOKS, seed_sample_data
from utils.helpers import (add_percentages, books_to_csv_bytes,
                           highest_and_lowest_category, stock_status)


@pytest.fixture
def db_path(tmp_path):
    """A fresh, initialised temporary database for each test."""
    path = tmp_path / "test_library.db"
    db.init_db(path)
    return path


def add(db_path, title, author, category, copies, **kwargs):
    return db.add_book(title, author, category, copies, db_path=db_path, **kwargs)


# TC01 ---------------------------------------------------------------------
def test_database_file_is_created(tmp_path):
    path = tmp_path / "new_library.db"
    assert not path.exists()
    db.init_db(path)
    assert path.exists()


# TC02 ---------------------------------------------------------------------
def test_books_table_has_required_schema(db_path):
    with sqlite3.connect(db_path) as conn:
        cols = {row[1]: row for row in conn.execute("PRAGMA table_info(books)")}
    assert list(cols) == ["book_id", "book_title", "author_name", "category", "available_copies"]
    assert cols["book_id"][2] == "INTEGER" and cols["book_id"][5] == 1          # primary key
    assert cols["book_title"][2] == "TEXT" and cols["book_title"][3] == 1       # NOT NULL
    assert cols["author_name"][2] == "TEXT" and cols["author_name"][3] == 1
    assert cols["category"][2] == "TEXT" and cols["category"][3] == 1
    assert cols["available_copies"][2] == "INTEGER" and cols["available_copies"][3] == 1


def test_init_db_is_safe_to_repeat(db_path):
    add(db_path, "Clean Code", "Robert C. Martin", "Programming", 3)
    db.init_db(db_path)  # simulates restarting the app
    assert db.get_total_records(db_path) == 1


# TC03 ---------------------------------------------------------------------
def test_add_book_inserts_record(db_path):
    new_id = add(db_path, "  Python Crash Course ", "Eric Matthes", "Programming", 10)
    assert new_id == 1
    book = db.get_all_books(db_path)[0]
    assert book == {
        "book_id": 1,
        "book_title": "Python Crash Course",  # whitespace trimmed
        "author_name": "Eric Matthes",
        "category": "Programming",
        "available_copies": 10,
    }


def test_records_persist_across_connections(db_path):
    add(db_path, "Deep Learning", "Ian Goodfellow", "Artificial Intelligence", 4)
    # A brand-new connection (like restarting Streamlit) still sees the record.
    with sqlite3.connect(db_path) as conn:
        assert conn.execute("SELECT book_title FROM books").fetchone()[0] == "Deep Learning"


# TC04 ---------------------------------------------------------------------
def test_get_all_books_returns_every_record(db_path):
    add(db_path, "Book A", "Author A", "Programming", 10)
    add(db_path, "Book B", "Author B", "Mathematics", 20)
    add(db_path, "Book C", "Author C", "Management", 15)
    books = db.get_all_books(db_path)
    assert [b["book_title"] for b in books] == ["Book A", "Book B", "Book C"]


# TC05 ---------------------------------------------------------------------
def test_total_copies_is_sum_not_row_count(db_path):
    add(db_path, "Book A", "Author A", "Programming", 10)
    add(db_path, "Book B", "Author B", "Mathematics", 20)
    add(db_path, "Book C", "Author C", "Management", 15)
    assert db.get_total_copies(db_path) == 45
    assert db.get_total_records(db_path) == 3


# TC06 ---------------------------------------------------------------------
def test_most_available_book(db_path):
    add(db_path, "Book A", "Author A", "Programming", 10)
    add(db_path, "Book B", "Author B", "Mathematics", 20)
    add(db_path, "Book C", "Author C", "Management", 15)
    top = db.get_most_available_book(db_path)
    assert top["book_title"] == "Book B" and top["available_copies"] == 20


def test_most_available_books_returns_all_ties(db_path):
    add(db_path, "Book A", "Author A", "Programming", 20)
    add(db_path, "Book B", "Author B", "Mathematics", 20)
    add(db_path, "Book C", "Author C", "Management", 5)
    tied = db.get_most_available_books(db_path)
    assert [b["book_title"] for b in tied] == ["Book A", "Book B"]
    assert db.get_most_available_book(db_path)["book_title"] == "Book A"  # lowest ID wins the single pick


# TC07 ---------------------------------------------------------------------
def test_category_summary_groups_correctly(db_path):
    add(db_path, "P1", "A", "Programming", 10)
    add(db_path, "P2", "B", "Programming", 5)
    add(db_path, "M1", "C", "Mathematics", 7)
    summary = {r["category"]: r for r in db.get_category_summary(db_path)}
    assert summary["Programming"] == {"category": "Programming", "book_records": 2, "total_copies": 15}
    assert summary["Mathematics"] == {"category": "Mathematics", "book_records": 1, "total_copies": 7}
    assert db.get_category_count(db_path) == 2


# TC08 ---------------------------------------------------------------------
def test_empty_database_is_handled(db_path):
    assert db.get_all_books(db_path) == []
    assert db.get_total_copies(db_path) == 0
    assert db.get_total_records(db_path) == 0
    assert db.get_category_count(db_path) == 0
    assert db.get_most_available_book(db_path) is None
    assert db.get_most_available_books(db_path) == []
    assert db.get_category_summary(db_path) == []
    assert db.get_top_books(5, db_path=db_path) == []
    assert db.get_recent_books(5, db_path=db_path) == []
    assert db.get_low_stock_books(db_path=db_path) == []
    assert db.search_books("x", db_path=db_path) == []
    assert db.get_stock_status_counts(db_path=db_path) == {"Out of Stock": 0, "Low Stock": 0, "In Stock": 0}
    assert add_percentages([]) == []
    assert highest_and_lowest_category([]) == (None, None)


# TC09 ---------------------------------------------------------------------
def test_negative_copies_rejected_by_validation(db_path):
    with pytest.raises(ValueError, match="negative"):
        add(db_path, "Bad Book", "Someone", "Programming", -1)
    assert db.get_total_records(db_path) == 0


def test_negative_copies_rejected_by_database_constraint(db_path):
    # Even if validation were bypassed, the CHECK constraint protects the table.
    with sqlite3.connect(db_path) as conn:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO books (book_title, author_name, category, available_copies) "
                "VALUES (?, ?, ?, ?)", ("Bad", "Someone", "Programming", -5))


# TC10 ---------------------------------------------------------------------
def test_zero_copies_are_allowed_and_counted(db_path):
    add(db_path, "Digital Design", "M. Morris Mano", "Electronics", 0)
    add(db_path, "Clean Code", "Robert C. Martin", "Programming", 6)
    assert db.get_total_records(db_path) == 2
    assert db.get_total_copies(db_path) == 6
    assert stock_status(0) == "Out of Stock"
    low = db.get_low_stock_books(db_path=db_path)
    assert [b["book_title"] for b in low] == ["Digital Design"]


def test_only_zero_copy_books(db_path):
    add(db_path, "Zero Book", "Author", "Mathematics", 0)
    assert db.get_most_available_book(db_path)["available_copies"] == 0
    pct = add_percentages(db.get_category_summary(db_path))
    assert pct[0]["percentage"] == 0.0  # no division by zero
    assert highest_and_lowest_category(db.get_category_summary(db_path)) == (None, None)


# Additional validation and feature tests -----------------------------------
@pytest.mark.parametrize("title, author, category, copies, message", [
    ("", "Author", "Programming", 1, "title"),
    ("   ", "Author", "Programming", 1, "title"),
    ("Title", "", "Programming", 1, "Author"),
    ("Title", "Author", None, 1, "category"),
    ("Title", "Author", "Cooking", 1, "category"),
    ("Title", "Author", "Programming", 2.5, "whole number"),
    ("Title", "Author", "Programming", "ten", "whole number"),
    ("Title", "Author", "Programming", True, "whole number"),
])
def test_invalid_input_is_rejected(db_path, title, author, category, copies, message):
    with pytest.raises(ValueError, match=message):
        add(db_path, title, author, category, copies)
    assert db.get_total_records(db_path) == 0


def test_duplicate_is_blocked_unless_allowed(db_path):
    add(db_path, "Clean Code", "Robert C. Martin", "Programming", 3)
    with pytest.raises(db.DuplicateBookError):
        add(db_path, "clean code ", "ROBERT C. MARTIN", "Programming", 5)
    # Same title by a different author, or another edition on purpose, is allowed.
    add(db_path, "Clean Code", "Another Author", "Programming", 2)
    add(db_path, "Clean Code", "Robert C. Martin", "Programming", 4, allow_duplicate=True)
    assert db.get_total_records(db_path) == 3


def test_search_is_case_insensitive_and_filters(db_path):
    add(db_path, "Python Crash Course", "Eric Matthes", "Programming", 18)
    add(db_path, "Python for Data Analysis", "Wes McKinney", "Data Science", 15)
    add(db_path, "Deep Learning", "Ian Goodfellow", "Artificial Intelligence", 7)
    assert len(db.search_books("PYTHON", db_path=db_path)) == 2
    assert [b["book_title"] for b in db.search_books(author_query="mckinney", db_path=db_path)] == \
        ["Python for Data Analysis"]
    assert len(db.search_books("python", categories=["Programming"], db_path=db_path)) == 1
    ordered = db.search_books(sort_by="Fewest copies", db_path=db_path)
    assert [b["available_copies"] for b in ordered] == [7, 15, 18]


def test_search_treats_sql_and_wildcards_as_plain_text(db_path):
    add(db_path, "100% Python", "Author", "Programming", 1)
    add(db_path, "Other Book", "Author", "Programming", 1)
    assert [b["book_title"] for b in db.search_books("100%", db_path=db_path)] == ["100% Python"]
    assert db.search_books("%", db_path=db_path)[0]["book_title"] == "100% Python"
    # An injection attempt is stored and searched as ordinary text.
    add(db_path, "x'); DROP TABLE books; --", "Mallory", "Programming", 1)
    assert db.get_total_records(db_path) == 3
    assert len(db.search_books("DROP TABLE", db_path=db_path)) == 1


def test_recent_top_and_low_stock(db_path):
    for i, copies in enumerate([8, 3, 0, 12, 5, 6], start=1):
        add(db_path, f"Book {i}", "Author", "Programming", copies)
    assert [b["book_id"] for b in db.get_recent_books(3, db_path=db_path)] == [6, 5, 4]
    assert [b["available_copies"] for b in db.get_top_books(3, db_path=db_path)] == [12, 8, 6]
    assert [b["available_copies"] for b in db.get_low_stock_books(db_path=db_path)] == [0, 3, 5]
    assert db.get_stock_status_counts(db_path=db_path) == {"Out of Stock": 1, "Low Stock": 2, "In Stock": 3}


def test_percentages_highest_and_lowest(db_path):
    add(db_path, "A", "X", "Programming", 30)
    add(db_path, "B", "X", "Mathematics", 10)
    add(db_path, "C", "X", "Management", 0)
    summary = db.get_category_summary(db_path)
    pct = {r["category"]: r["percentage"] for r in add_percentages(summary)}
    assert pct == {"Programming": 75.0, "Mathematics": 25.0, "Management": 0.0}
    highest, lowest = highest_and_lowest_category(summary)
    assert highest["category"] == "Programming"
    assert lowest["category"] == "Mathematics"  # Management (zero copies) is excluded


def test_csv_export_contains_database_records(db_path):
    add(db_path, "Clean Code", "Robert C. Martin", "Programming", 12)
    csv_text = books_to_csv_bytes(db.get_all_books(db_path)).decode("utf-8-sig")
    lines = csv_text.strip().splitlines()
    assert lines[0] == "Book ID,Book Title,Author Name,Category,Available Copies"
    assert lines[1] == "1,Clean Code,Robert C. Martin,Programming,12"
    assert books_to_csv_bytes([]).decode("utf-8-sig").strip() == \
        "Book ID,Book Title,Author Name,Category,Available Copies"


def test_sample_data_only_seeds_empty_database(db_path):
    assert seed_sample_data(db_path) == len(SAMPLE_BOOKS)
    assert seed_sample_data(db_path) == 0  # second run adds nothing
    assert db.get_total_records(db_path) == len(SAMPLE_BOOKS)
    assert db.get_category_count(db_path) == 6


def test_database_status_report(db_path):
    add(db_path, "A", "X", "Programming", 4)
    status = db.get_database_status(db_path)
    assert status["connected"] and status["table_exists"]
    assert status["record_count"] == 1 and status["total_copies"] == 4
    assert [c["Column"] for c in status["columns"]][0] == "book_id"


def test_unopenable_database_raises_friendly_error(tmp_path):
    bad_path = tmp_path / "missing_folder" / "library.db"
    with pytest.raises(db.LibraryDatabaseError):
        db.init_db(bad_path)


# ---------------------------------------------------------------------------
# Remove Book (TC44 - TC55)
# ---------------------------------------------------------------------------

def _rows(db_path):
    with sqlite3.connect(db_path) as conn:
        return conn.execute("SELECT * FROM books ORDER BY book_id").fetchall()


# TC44
def test_remove_book_deletes_exactly_that_record(db_path):
    a = add(db_path, "Alpha", "X", "Programming", 3)
    b = add(db_path, "Beta", "Y", "Mathematics", 4)
    assert db.remove_book(a, db_path=db_path) is True
    assert [r[0] for r in _rows(db_path)] == [b]


# TC45
def test_remove_book_persists_across_connections(db_path):
    a = add(db_path, "Alpha", "X", "Programming", 3)
    db.remove_book(a, db_path=db_path)
    with sqlite3.connect(db_path) as conn:  # a brand-new connection
        assert conn.execute("SELECT COUNT(*) FROM books WHERE book_id = ?", (a,)).fetchone()[0] == 0


# TC46
def test_remove_missing_id_returns_false_and_changes_nothing(db_path):
    add(db_path, "Alpha", "X", "Programming", 3)
    add(db_path, "Beta", "Y", "Mathematics", 4)
    before = _rows(db_path)
    assert db.remove_book(999, db_path=db_path) is False
    assert _rows(db_path) == before


# TC47
def test_remove_keeps_other_records_and_same_title_twin(db_path):
    first = add(db_path, "Clean Code", "Robert C. Martin", "Programming", 2)
    second = add(db_path, "Clean Code", "Robert C. Martin", "Programming", 5, allow_duplicate=True)
    other = add(db_path, "Calculus", "Stewart", "Mathematics", 7)
    before = {r[0]: r for r in _rows(db_path)}
    assert db.remove_book(first, db_path=db_path)
    after = {r[0]: r for r in _rows(db_path)}
    assert set(after) == {second, other}
    assert after[second] == before[second] and after[other] == before[other]


# TC48
def test_totals_recalculated_after_remove(db_path):
    add(db_path, "Book A", "A", "Programming", 10)
    b = add(db_path, "Book B", "B", "Mathematics", 20)
    add(db_path, "Book C", "C", "Management", 15)
    db.remove_book(b, db_path=db_path)
    assert db.get_total_copies(db_path) == 25
    assert db.get_total_records(db_path) == 2


# TC49
def test_most_available_updates_after_top_book_removed(db_path):
    top = add(db_path, "Top", "A", "Programming", 30)
    add(db_path, "Tie One", "B", "Mathematics", 12)
    add(db_path, "Tie Two", "C", "Management", 12)
    add(db_path, "Small", "D", "Electronics", 1)
    assert db.get_most_available_book(db_path)["book_title"] == "Top"
    db.remove_book(top, db_path=db_path)
    assert db.get_most_available_book(db_path)["book_title"] == "Tie One"
    assert [b["book_title"] for b in db.get_most_available_books(db_path)] == ["Tie One", "Tie Two"]


# TC50
def test_category_summary_updates_and_category_disappears(db_path):
    p1 = add(db_path, "P1", "A", "Programming", 4)
    add(db_path, "P2", "B", "Programming", 6)
    only_math = add(db_path, "M1", "C", "Mathematics", 9)
    db.remove_book(p1, db_path=db_path)
    summary = {r["category"]: r for r in db.get_category_summary(db_path)}
    assert summary["Programming"]["book_records"] == 1
    assert summary["Programming"]["total_copies"] == 6
    db.remove_book(only_math, db_path=db_path)
    assert "Mathematics" not in {r["category"] for r in db.get_category_summary(db_path)}


# TC51
def test_removing_last_book_leaves_valid_empty_database(db_path):
    only = add(db_path, "Only", "A", "Programming", 5)
    assert db.remove_book(only, db_path=db_path)
    assert db.get_all_books(db_path) == []
    assert db.get_total_copies(db_path) == 0
    assert db.get_total_records(db_path) == 0
    assert db.get_most_available_book(db_path) is None
    assert db.get_category_summary(db_path) == []
    status = db.get_database_status(db_path)
    assert status["connected"] and status["table_exists"] and status["record_count"] == 0
    assert add(db_path, "Next", "B", "Programming", 1) > 0  # the table still accepts records


# TC52
def test_book_with_zero_copies_can_be_removed(db_path):
    zero = add(db_path, "Out", "A", "Programming", 0)
    assert db.remove_book(zero, db_path=db_path) is True
    assert db.get_total_records(db_path) == 0


# TC53
@pytest.mark.parametrize("bad_id", [None, 0, -1, 2.5, "abc", True, "1 OR 1=1", "1"])
def test_invalid_book_ids_are_rejected(db_path, bad_id):
    add(db_path, "Alpha", "X", "Programming", 3)
    add(db_path, "Beta", "Y", "Mathematics", 4)
    before = _rows(db_path)
    with pytest.raises(ValueError, match="Book ID must be a positive whole number"):
        db.remove_book(bad_id, db_path=db_path)
    assert _rows(db_path) == before


# TC54
def test_autoincrement_ids_are_not_reused(db_path):
    add(db_path, "Alpha", "X", "Programming", 3)
    highest = add(db_path, "Beta", "Y", "Mathematics", 4)
    db.remove_book(highest, db_path=db_path)
    assert add(db_path, "Gamma", "Z", "Management", 2) > highest


# TC55
def test_remove_book_reports_database_errors_in_friendly_form(tmp_path):
    with pytest.raises(db.LibraryDatabaseError):
        db.remove_book(1, db_path=tmp_path / "missing_folder" / "library.db")
