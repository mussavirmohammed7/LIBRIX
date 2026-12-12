"""
Smoke tests for the Streamlit pages, using Streamlit's built-in AppTest.

Each page is executed headlessly against a temporary database, both empty and
filled with sample data, and must finish without raising an exception.
The real library.db is never used.
"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import database as db
from seed_data import seed_sample_data

APP_FILE = str(Path(__file__).resolve().parent.parent / "app.py")

PAGES = [
    "app_pages/1_Dashboard.py",
    "app_pages/2_Add_Book.py",
    "app_pages/3_Book_Inventory.py",
    "app_pages/4_Analytics.py",
    "app_pages/5_Database_Status.py",
]


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    path = tmp_path / "app_test_library.db"
    monkeypatch.setattr(db, "DEFAULT_DB_PATH", path)
    return path


def run_page(page):
    at = AppTest.from_file(APP_FILE, default_timeout=60)
    at.run()
    if page != PAGES[0]:
        at.switch_page(page)
        at.run()
    return at


@pytest.mark.parametrize("page", PAGES)
def test_page_runs_on_empty_database(temp_db, page):
    at = run_page(page)
    assert not at.exception, [e.value for e in at.exception]
    assert temp_db.exists()  # app start-up created the database file


@pytest.mark.parametrize("page", PAGES)
def test_page_runs_with_sample_data(temp_db, page):
    seed_sample_data(temp_db)
    at = run_page(page)
    assert not at.exception, [e.value for e in at.exception]


def test_add_book_form_saves_to_database(temp_db):
    at = run_page("app_pages/2_Add_Book.py")
    at.text_input[0].input("Clean Code")
    at.text_input[1].input("Robert C. Martin")
    at.selectbox[0].select("Programming")
    at.number_input[0].set_value(7)
    at.button[0].click()
    at.run()
    assert not at.exception
    books = db.get_all_books(temp_db)
    assert len(books) == 1 and books[0]["available_copies"] == 7
    assert at.text_input[0].value == ""  # the form was reset after saving


def test_add_book_form_rejects_empty_title(temp_db):
    at = run_page("app_pages/2_Add_Book.py")
    at.text_input[1].input("Someone")
    at.selectbox[0].select("Programming")
    at.button[0].click()
    at.run()
    assert db.get_total_records(temp_db) == 0
    assert any("Book title cannot be empty" in m.value for m in at.markdown)


def _text(at):
    return " ".join(m.value for m in at.markdown)


def test_dashboard_figures_match_sqlite(temp_db):
    import sqlite3
    seed_sample_data(temp_db)
    at = run_page(PAGES[0])
    assert not at.exception
    text = _text(at)
    with sqlite3.connect(temp_db) as conn:
        total, records = conn.execute("SELECT SUM(available_copies), COUNT(*) FROM books").fetchone()
        top = conn.execute("SELECT book_title, available_copies FROM books "
                           "ORDER BY available_copies DESC LIMIT 2").fetchall()
        in_stock = conn.execute("SELECT COUNT(*) FROM books WHERE available_copies > 5").fetchone()[0]
    assert f"<b>{total} available copies</b>" in text
    assert f"<b>{records} titles</b>" in text
    assert f"{round(in_stock / records * 100)}%" in text                      # stock health
    assert f"<b>{round(top[0][1] / total * 100)}%</b> of all available copies" in text
    assert f"<b>{top[0][1] - top[1][1]}</b> more than the next book" in text   # lead over runner-up


def test_dashboard_handles_ties_and_zero_copies(temp_db):
    db.init_db(temp_db)
    db.add_book("Tie One", "A", "Programming", 0, db_path=temp_db)
    db.add_book("Tie Two", "B", "Mathematics", 0, db_path=temp_db)
    at = run_page(PAGES[0])
    assert not at.exception
    text = _text(at)
    assert "Tied with <b>Tie Two</b>" in text
    assert "0%" in text  # nothing in stock, no division error
