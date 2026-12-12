"""
Functional audit tests for LIBRIX (written for the "strict senior database
engineer" audit prompt). Each test checks one audit point against the real
implementation and a temporary database. The real library.db is never used.

Run from the LIBRIX folder:
    python -m pytest tests/test_audit.py -v
"""

import ast
import random
import sqlite3
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import database as db

ROOT = Path(__file__).resolve().parent.parent
APP_FILE = str(ROOT / "app.py")


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "audit_library.db"
    db.init_db(path)
    return path


@pytest.fixture
def app_db(tmp_path, monkeypatch):
    """Point the Streamlit app at a temporary database."""
    path = tmp_path / "audit_app.db"
    monkeypatch.setattr(db, "DEFAULT_DB_PATH", path)
    return path


def raw_rows(path):
    """Read the table directly with sqlite3, bypassing all LIBRIX code."""
    with sqlite3.connect(path) as conn:
        return conn.execute(
            "SELECT book_id, book_title, author_name, category, available_copies FROM books"
        ).fetchall()


def random_library(path, n=60, seed=7):
    rng = random.Random(seed)
    for i in range(n):
        db.add_book(f"Book {i}", f"Author {rng.randint(1, 20)}", rng.choice(db.CATEGORIES),
                    rng.randint(0, 40), db_path=path)


def page_text(at):
    return " ".join(m.value for m in at.markdown)


# ---------------------------------------------------------------------------
# AUD-01  Add Book: the record is really written to the SQLite file
# ---------------------------------------------------------------------------
def test_aud01_add_book_writes_to_sqlite_file(db_path):
    new_id = db.add_book("Clean Code", "Robert C. Martin", "Programming", 12, db_path=db_path)
    assert raw_rows(db_path) == [(new_id, "Clean Code", "Robert C. Martin", "Programming", 12)]


# ---------------------------------------------------------------------------
# AUD-02  Persistence across a real restart (a brand-new Python process)
# ---------------------------------------------------------------------------
def test_aud02_records_survive_process_restart(tmp_path):
    path = tmp_path / "restart.db"
    script = (
        "import sys; sys.path.insert(0, sys.argv[1]); import database as db; "
        "p = sys.argv[2]; db.init_db(p); "
        "print(db.get_total_records(p), db.get_total_copies(p)) if sys.argv[3] == 'read' "
        "else db.add_book('Deep Learning', 'Ian Goodfellow', 'Artificial Intelligence', 9, db_path=p)"
    )
    subprocess.run([sys.executable, "-c", script, str(ROOT), str(path), "write"], check=True)
    out = subprocess.run([sys.executable, "-c", script, str(ROOT), str(path), "read"],
                         check=True, capture_output=True, text=True).stdout.split()
    assert out == ["1", "9"]


def test_aud02b_app_restart_keeps_records(app_db):
    at = AppTest.from_file(APP_FILE, default_timeout=60).run()
    db.add_book("Clean Code", "Robert C. Martin", "Programming", 12, db_path=app_db)
    # A completely new app session (as after restarting Streamlit)
    at2 = AppTest.from_file(APP_FILE, default_timeout=60).run()
    assert not at.exception and not at2.exception
    assert "Clean Code" in page_text(at2)


# ---------------------------------------------------------------------------
# AUD-03  Total Books is SUM(available_copies); records are counted separately
# ---------------------------------------------------------------------------
def test_aud03_total_is_sum_and_records_are_count(db_path):
    random_library(db_path)
    rows = raw_rows(db_path)
    assert db.get_total_copies(db_path) == sum(r[4] for r in rows)
    assert db.get_total_records(db_path) == len(rows)
    assert db.get_total_copies(db_path) != db.get_total_records(db_path)


# ---------------------------------------------------------------------------
# AUD-04  Most Available Book matches a brute-force check, including ties
# ---------------------------------------------------------------------------
def test_aud04_most_available_matches_brute_force(db_path):
    random_library(db_path, seed=11)
    rows = raw_rows(db_path)
    best = max(r[4] for r in rows)
    expected_ids = sorted(r[0] for r in rows if r[4] == best)
    assert [b["book_id"] for b in db.get_most_available_books(db_path)] == expected_ids
    assert db.get_most_available_book(db_path)["book_id"] == expected_ids[0]


def test_aud04b_most_available_query_uses_order_by_limit():
    source = Path(db.__file__).read_text(encoding="utf-8")
    fn = source[source.index("def get_most_available_book("):source.index("def get_most_available_books(")]
    assert "ORDER BY available_copies DESC" in fn and "LIMIT 1" in fn


# ---------------------------------------------------------------------------
# AUD-05  Category Summary uses SQL GROUP BY and matches a manual grouping
# ---------------------------------------------------------------------------
def test_aud05_category_summary_uses_group_by_and_is_correct(db_path, monkeypatch):
    random_library(db_path, seed=3)
    executed = []
    real_connect = sqlite3.connect

    def tracing_connect(*args, **kwargs):
        conn = real_connect(*args, **kwargs)
        conn.set_trace_callback(executed.append)
        return conn

    monkeypatch.setattr(db.sqlite3, "connect", tracing_connect)
    summary = db.get_category_summary(db_path)
    assert any("GROUP BY category" in sql for sql in executed)

    expected = defaultdict(lambda: [0, 0])
    for _, _, _, cat, copies in raw_rows(db_path):
        expected[cat][0] += 1
        expected[cat][1] += copies
    assert {r["category"]: [r["book_records"], r["total_copies"]] for r in summary} == dict(expected)


# ---------------------------------------------------------------------------
# AUD-06  Empty database: every page renders and shows zero / empty states
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("page, expected_text", [
    (None, "Your library is empty"),
    ("app_pages/3_Book_Inventory.py", "No books in the library yet"),
    ("app_pages/4_Analytics.py", "No data to analyse yet"),
])
def test_aud06_empty_database_pages(app_db, page, expected_text):
    at = AppTest.from_file(APP_FILE, default_timeout=60).run()
    if page:
        at.switch_page(page)
        at.run()
    assert not at.exception
    assert expected_text in page_text(at)


# ---------------------------------------------------------------------------
# AUD-07  Negative copies are rejected (Python validation, DB constraint, UI)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("bad", [-1, -100, "-5"])
def test_aud07_negative_copies_rejected(db_path, bad):
    with pytest.raises(ValueError):
        db.add_book("Book", "Author", "Programming", bad, db_path=db_path)
    assert raw_rows(db_path) == []


@pytest.mark.parametrize("bad_value", [-3, 2.5, "abc", "5 copies", None])
def test_aud07b_database_rejects_invalid_copies_even_with_raw_sql(db_path, bad_value):
    with sqlite3.connect(db_path) as conn:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO books (book_title, author_name, category, available_copies) "
                         "VALUES (?, ?, ?, ?)", ("T", "A", "Programming", bad_value))


def test_aud07c_ui_number_input_does_not_allow_negative(app_db):
    at = AppTest.from_file(APP_FILE, default_timeout=60).run()
    at.switch_page("app_pages/2_Add_Book.py")
    at.run()
    assert at.number_input[0].min == 0


def test_aud07d_constraint_violation_is_reported_as_friendly_error(db_path, monkeypatch):
    # Bypass Python validation to prove the database rule still blocks the insert
    monkeypatch.setattr(db, "validate_book", lambda t, a, c, n: (t, a, c, n))
    with pytest.raises(ValueError, match="database rule"):
        db.add_book("Book", "Author", "Programming", -7, db_path=db_path)
    assert raw_rows(db_path) == []


# ---------------------------------------------------------------------------
# AUD-08  Parameterized queries: no user value is ever formatted into SQL text
# ---------------------------------------------------------------------------
ALLOWED_SQL_NAMES = {"TABLE_NAME", "BOOK_COLUMNS", "where", "order", "placeholders", "_category_list_sql"}


def test_aud08_sql_text_only_contains_constants():
    tree = ast.parse(Path(db.__file__).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            text = "".join(p.value for p in node.values if isinstance(p, ast.Constant))
            if any(k in text.upper() for k in ("SELECT", "INSERT", "UPDATE", "DELETE", "CREATE", "PRAGMA")):
                names = {n.id for v in node.values if isinstance(v, ast.FormattedValue)
                         for n in ast.walk(v.value) if isinstance(n, ast.Name)}
                assert names <= ALLOWED_SQL_NAMES, f"Unexpected value in SQL text: {names}"


def test_aud08b_injection_text_is_stored_literally(db_path):
    evil = "Robert'); DROP TABLE books; --"
    db.add_book(evil, evil, "Programming", 1, db_path=db_path)
    assert raw_rows(db_path)[0][1] == evil
    assert db.search_books(evil, evil, db_path=db_path)[0]["book_title"] == evil
    assert db.search_books("' OR '1'='1", db_path=db_path) == []


# ---------------------------------------------------------------------------
# AUD-09  Duplicate submissions
# ---------------------------------------------------------------------------
def fill_form(at, title, author, category, copies):
    at.text_input[0].input(title)
    at.text_input[1].input(author)
    at.selectbox[0].select(category)
    at.number_input[0].set_value(copies)


def test_aud09_resubmitting_the_same_book_is_blocked(app_db):
    at = AppTest.from_file(APP_FILE, default_timeout=60).run()
    at.switch_page("app_pages/2_Add_Book.py")
    at.run()
    fill_form(at, "Clean Code", "Robert C. Martin", "Programming", 5)
    at.button[0].click()
    at.run()
    fill_form(at, "clean  code ", "ROBERT C. MARTIN", "Programming", 5)  # same book, typed differently
    at.button[0].click()
    at.run()
    assert not at.exception
    assert len(raw_rows(app_db)) == 1
    assert "already in the library" in page_text(at)


def test_aud09b_whitespace_variants_are_duplicates(db_path):
    db.add_book("Clean Code", "Robert C. Martin", "Programming", 3, db_path=db_path)
    with pytest.raises(db.DuplicateBookError):
        db.add_book("Clean   Code", "Robert  C.  Martin", "Programming", 3, db_path=db_path)


def test_aud09c_unicode_case_variants_are_duplicates_and_searchable(db_path):
    db.add_book("Çalculus Élémentaire", "Émile Dupont", "Mathematics", 3, db_path=db_path)
    with pytest.raises(db.DuplicateBookError):
        db.add_book("ÇALCULUS ÉLÉMENTAIRE", "émile dupont", "Mathematics", 3, db_path=db_path)
    assert len(db.search_books("çalculus", "ÉMILE", db_path=db_path)) == 1


def test_aud09d_same_form_cannot_be_saved_twice():
    source = (ROOT / "app_pages" / "2_Add_Book.py").read_text(encoding="utf-8")
    assert "saved_form_ids" in source  # a form instance is saved at most once


# ---------------------------------------------------------------------------
# AUD-10  Every dashboard figure comes from SQLite (changes made directly in
#         the database file show up on the next run, with no caching)
# ---------------------------------------------------------------------------
def test_aud10_dashboard_figures_follow_the_database(app_db):
    db.init_db(app_db)
    db.add_book("Book A", "X", "Programming", 10, db_path=app_db)
    db.add_book("Book B", "Y", "Mathematics", 20, db_path=app_db)
    at = AppTest.from_file(APP_FILE, default_timeout=60).run()
    text = page_text(at)
    assert ">30<" in text and ">2<" in text and "Book B" in text

    # Change the data behind the app's back with plain sqlite3
    with sqlite3.connect(app_db) as conn:
        conn.execute("INSERT INTO books (book_title, author_name, category, available_copies) "
                     "VALUES ('Book C', 'Z', 'Electronics', 70)")
    at.run()
    text = page_text(at)
    assert ">100<" in text      # new SUM
    assert ">3<" in text        # new COUNT
    assert "Book C" in text     # new most available book
    assert "3 of 6" in text     # categories covered


def test_aud10b_pages_call_database_not_constants():
    for page in (ROOT / "app_pages").glob("*.py"):
        tree = ast.parse(page.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "kpi_card":
                value_arg = node.args[1]
                # The only literal allowed is the "—" placeholder shown when there is no data.
                is_literal_number = isinstance(value_arg, ast.Constant) and value_arg.value != "—"
                assert not is_literal_number, f"Hard-coded KPI value in {page.name}"


# ---------------------------------------------------------------------------
# AUD-11  A database failure while a page runs shows a message, not a crash
# ---------------------------------------------------------------------------
def test_aud11_database_error_during_page_is_handled(app_db, monkeypatch):
    db.init_db(app_db)
    db.add_book("Book A", "X", "Programming", 10, db_path=app_db)

    def broken(*args, **kwargs):
        raise db.LibraryDatabaseError("Database error: database is locked")

    monkeypatch.setattr(db, "get_category_summary", broken)
    at = AppTest.from_file(APP_FILE, default_timeout=60).run()
    assert not at.exception
    assert "database is locked" in page_text(at)
