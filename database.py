"""
database.py - SQLite data layer for LIBRIX.

Every read and write in the application goes through this module.
All SQL uses parameterized queries (the "?" placeholders), so user input is
never pasted into SQL text. This prevents SQL injection.

Each function accepts an optional ``db_path`` argument. The app uses the
default (library.db next to this file); the tests pass a temporary file so the
real library database is never touched.
"""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DB_NAME = "library.db"
TABLE_NAME = "books"

# LIBRIX_DB_PATH lets you point the app at another database file if needed.
DEFAULT_DB_PATH = Path(os.environ.get("LIBRIX_DB_PATH", BASE_DIR / DB_NAME))

CATEGORIES = [
    "Programming",
    "Artificial Intelligence",
    "Data Science",
    "Mathematics",
    "Electronics",
    "Management",
]

# Application-defined stock threshold: 1 to LOW_STOCK_THRESHOLD copies = "Low Stock".
LOW_STOCK_THRESHOLD = 5

MAX_TEXT_LENGTH = 200
MAX_COPIES = 100_000

_category_list_sql = ", ".join(f"'{c}'" for c in CATEGORIES)  # fixed constants, not user input

CREATE_TABLE_SQL = f"""
CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
    book_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    book_title       TEXT    NOT NULL CHECK (length(trim(book_title)) > 0),
    author_name      TEXT    NOT NULL CHECK (length(trim(author_name)) > 0),
    category         TEXT    NOT NULL CHECK (category IN ({_category_list_sql})),
    available_copies INTEGER NOT NULL CHECK (typeof(available_copies) = 'integer'
                                             AND available_copies >= 0)
)
"""

BOOK_COLUMNS = "book_id, book_title, author_name, category, available_copies"


# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------

class LibraryDatabaseError(Exception):
    """Raised when the SQLite database cannot be opened or queried."""


class DuplicateBookError(Exception):
    """Raised when an identical book (title + author + category) already exists."""

    def __init__(self, existing_book):
        self.existing_book = existing_book
        super().__init__(
            f"'{existing_book['book_title']}' by {existing_book['author_name']} "
            f"already exists in {existing_book['category']} (Book ID {existing_book['book_id']})."
        )


# ---------------------------------------------------------------------------
# Connection handling
# ---------------------------------------------------------------------------

def _resolve(db_path):
    return Path(db_path) if db_path else DEFAULT_DB_PATH


def _casefold(value):
    """Unicode-aware lower-casing used by SQL comparisons (SQLite's own lower() is ASCII-only)."""
    return value.casefold() if isinstance(value, str) else value


@contextmanager
def get_connection(db_path=None):
    """
    Open a SQLite connection, commit on success, roll back on error and
    always close the connection when the ``with`` block ends.
    """
    conn = None
    try:
        conn = sqlite3.connect(_resolve(db_path), timeout=10)
        conn.row_factory = sqlite3.Row  # rows behave like dictionaries
        # casefold(x) in SQL = Python's str.casefold, for case-insensitive matching of any language
        conn.create_function("casefold", 1, _casefold, deterministic=True)
        yield conn
        conn.commit()
    except sqlite3.IntegrityError:
        if conn is not None:
            conn.rollback()
        raise
    except sqlite3.Error as exc:
        if conn is not None:
            conn.rollback()
        raise LibraryDatabaseError(f"Database error: {exc}") from exc
    finally:
        if conn is not None:
            conn.close()


def init_db(db_path=None):
    """Create library.db and the books table if they do not exist yet."""
    with get_connection(db_path) as conn:
        conn.execute(CREATE_TABLE_SQL)


def _rows_to_dicts(rows):
    return [dict(row) for row in rows]


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_book(book_title, author_name, category, available_copies):
    """
    Check user input and return cleaned values.
    Raises ValueError with a readable message when something is wrong.
    """
    # Trim the ends and collapse repeated inner spaces ("Clean   Code" -> "Clean Code")
    title = " ".join(str(book_title or "").split())
    author = " ".join(str(author_name or "").split())

    if not title:
        raise ValueError("Book title cannot be empty.")
    if not author:
        raise ValueError("Author name cannot be empty.")
    if len(title) > MAX_TEXT_LENGTH or len(author) > MAX_TEXT_LENGTH:
        raise ValueError(f"Title and author must be at most {MAX_TEXT_LENGTH} characters.")
    if category not in CATEGORIES:
        raise ValueError("Please select a valid category.")

    # bool is a subclass of int in Python, so reject it explicitly.
    if isinstance(available_copies, bool):
        raise ValueError("Available copies must be a whole number.")
    if isinstance(available_copies, float):
        if not available_copies.is_integer():
            raise ValueError("Available copies must be a whole number.")
        available_copies = int(available_copies)
    if isinstance(available_copies, str):
        text = available_copies.strip()
        if not text.lstrip("-").isdigit():
            raise ValueError("Available copies must be a whole number.")
        available_copies = int(text)
    if not isinstance(available_copies, int):
        raise ValueError("Available copies must be a whole number.")
    if available_copies < 0:
        raise ValueError("Available copies cannot be negative.")
    if available_copies > MAX_COPIES:
        raise ValueError(f"Available copies cannot exceed {MAX_COPIES:,}.")

    return title, author, category, available_copies


# ---------------------------------------------------------------------------
# Feature 1: Add Book
# ---------------------------------------------------------------------------

_DUPLICATE_SQL = f"""
    SELECT {BOOK_COLUMNS} FROM {TABLE_NAME}
    WHERE casefold(book_title) = casefold(?)
      AND casefold(author_name) = casefold(?)
      AND category = ?
    ORDER BY book_id
    LIMIT 1
"""


def find_duplicate(book_title, author_name, category, db_path=None):
    """Return an existing book with the same title, author and category (case-insensitive)."""
    title = " ".join(book_title.split())
    author = " ".join(author_name.split())
    with get_connection(db_path) as conn:
        row = conn.execute(_DUPLICATE_SQL, (title, author, category)).fetchone()
    return dict(row) if row else None


def add_book(book_title, author_name, category, available_copies,
             allow_duplicate=False, db_path=None):
    """
    Validate and insert a book. Returns the new book_id.

    A record with the same title, author and category is rejected with
    DuplicateBookError unless ``allow_duplicate`` is True (for example, a
    different edition that the librarian wants to track separately).

    The duplicate check and the INSERT run inside ONE write transaction
    (BEGIN IMMEDIATE), so two submissions arriving at the same moment cannot
    both pass the check and create two copies of the same record.
    """
    title, author, category, copies = validate_book(
        book_title, author_name, category, available_copies
    )

    try:
        with get_connection(db_path) as conn:
            conn.execute("BEGIN IMMEDIATE")  # lock the database for this check-then-insert
            if not allow_duplicate:
                existing = conn.execute(_DUPLICATE_SQL, (title, author, category)).fetchone()
                if existing:
                    raise DuplicateBookError(dict(existing))
            cursor = conn.execute(
                f"""
                INSERT INTO {TABLE_NAME} (book_title, author_name, category, available_copies)
                VALUES (?, ?, ?, ?)
                """,
                (title, author, category, copies),
            )
            return cursor.lastrowid
    except sqlite3.IntegrityError as exc:
        raise ValueError(f"The record was rejected by a database rule ({exc}).") from exc


# ---------------------------------------------------------------------------
# Remove Book
# ---------------------------------------------------------------------------

def validate_book_id(book_id):
    """
    Check that ``book_id`` is a positive whole number and return it.
    Raises ValueError with a readable message otherwise.

    Only real Python integers are accepted. Text (including "5" or
    "1 OR 1=1"), floats, booleans, None, 0 and negative numbers are rejected.
    """
    # bool is a subclass of int in Python, so reject it explicitly.
    if isinstance(book_id, bool) or not isinstance(book_id, int):
        raise ValueError("Book ID must be a positive whole number.")
    if book_id <= 0:
        raise ValueError("Book ID must be a positive whole number.")
    return book_id


def remove_book(book_id, db_path=None):
    """
    Permanently delete the book with this ``book_id``.

    Returns True if a record was deleted and False if no book has that ID
    (for example, it was already removed). Nothing else is changed.
    The DELETE runs in its own write transaction, so it either happens
    completely or not at all.
    """
    book_id = validate_book_id(book_id)
    with get_connection(db_path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        cursor = conn.execute(f"DELETE FROM {TABLE_NAME} WHERE book_id = ?", (book_id,))
        return cursor.rowcount == 1


# ---------------------------------------------------------------------------
# Feature 2: View Books (with search, filter and sort)
# ---------------------------------------------------------------------------

SORT_OPTIONS = {
    "Most copies": "available_copies DESC, book_id ASC",
    "Fewest copies": "available_copies ASC, book_id ASC",
    "Newest first": "book_id DESC",
    "Oldest first": "book_id ASC",
    "Title A-Z": "book_title COLLATE NOCASE ASC, book_id ASC",
}


def _escape_like(text):
    """Escape LIKE wildcards so a search for '50%' matches the literal text."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def get_all_books(db_path=None):
    """Return every book, ordered by book_id."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            f"SELECT {BOOK_COLUMNS} FROM {TABLE_NAME} ORDER BY book_id"
        ).fetchall()
    return _rows_to_dicts(rows)


def search_books(title_query="", author_query="", categories=None,
                 sort_by="Most copies", db_path=None):
    """
    Case-insensitive search on title and author, optional category filter and sort.
    Every filter runs in SQL against the real database.
    """
    clauses, params = [], []

    if title_query and title_query.strip():
        clauses.append("casefold(book_title) LIKE ? ESCAPE '\\'")
        params.append(f"%{_escape_like(title_query.strip().casefold())}%")
    if author_query and author_query.strip():
        clauses.append("casefold(author_name) LIKE ? ESCAPE '\\'")
        params.append(f"%{_escape_like(author_query.strip().casefold())}%")
    if categories:
        placeholders = ", ".join("?" for _ in categories)
        clauses.append(f"category IN ({placeholders})")
        params.extend(categories)

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    # The ORDER BY text comes only from our fixed SORT_OPTIONS dictionary.
    order = SORT_OPTIONS.get(sort_by, SORT_OPTIONS["Most copies"])

    with get_connection(db_path) as conn:
        rows = conn.execute(
            f"SELECT {BOOK_COLUMNS} FROM {TABLE_NAME} {where} ORDER BY {order}",
            params,
        ).fetchall()
    return _rows_to_dicts(rows)


# ---------------------------------------------------------------------------
# Feature 3: Total Books
# ---------------------------------------------------------------------------

def get_total_copies(db_path=None):
    """Total available books = SUM of available_copies (not the number of rows)."""
    with get_connection(db_path) as conn:
        value = conn.execute(
            f"SELECT COALESCE(SUM(available_copies), 0) FROM {TABLE_NAME}"
        ).fetchone()[0]
    return int(value)


def get_total_records(db_path=None):
    """Number of unique book records (rows)."""
    with get_connection(db_path) as conn:
        return conn.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}").fetchone()[0]


def get_category_count(db_path=None):
    """Number of categories that have at least one book record."""
    with get_connection(db_path) as conn:
        return conn.execute(
            f"SELECT COUNT(DISTINCT category) FROM {TABLE_NAME}"
        ).fetchone()[0]


# ---------------------------------------------------------------------------
# Feature 4: Most Available Book
# ---------------------------------------------------------------------------

def get_most_available_book(db_path=None):
    """
    The single highest-stock record using ORDER BY ... LIMIT 1.
    Ties are broken by the lowest book_id (the earliest record).
    Returns None for an empty database.
    """
    with get_connection(db_path) as conn:
        row = conn.execute(
            f"""
            SELECT {BOOK_COLUMNS} FROM {TABLE_NAME}
            ORDER BY available_copies DESC, book_id ASC
            LIMIT 1
            """
        ).fetchone()
    return dict(row) if row else None


def get_most_available_books(db_path=None):
    """
    All books tied for the highest stock. The top value is found with
    ORDER BY ... LIMIT 1, then every record with that value is returned.
    """
    top = get_most_available_book(db_path)
    if top is None:
        return []
    with get_connection(db_path) as conn:
        rows = conn.execute(
            f"""
            SELECT {BOOK_COLUMNS} FROM {TABLE_NAME}
            WHERE available_copies = ?
            ORDER BY book_id ASC
            """,
            (top["available_copies"],),
        ).fetchall()
    return _rows_to_dicts(rows)


# ---------------------------------------------------------------------------
# Feature 5: Category Summary
# ---------------------------------------------------------------------------

def get_category_summary(db_path=None):
    """
    Per category: number of book records and total available copies (GROUP BY).
    Only categories that have at least one record are returned.
    """
    with get_connection(db_path) as conn:
        rows = conn.execute(
            f"""
            SELECT category,
                   COUNT(*)                           AS book_records,
                   COALESCE(SUM(available_copies), 0) AS total_copies
            FROM {TABLE_NAME}
            GROUP BY category
            ORDER BY total_copies DESC, category ASC
            """
        ).fetchall()
    return _rows_to_dicts(rows)


# ---------------------------------------------------------------------------
# Dashboard helpers
# ---------------------------------------------------------------------------

def get_top_books(limit=5, db_path=None):
    """Books with the most available copies."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            f"""
            SELECT {BOOK_COLUMNS} FROM {TABLE_NAME}
            ORDER BY available_copies DESC, book_id ASC
            LIMIT ?
            """,
            (int(limit),),
        ).fetchall()
    return _rows_to_dicts(rows)


def get_recent_books(limit=5, db_path=None):
    """Latest additions, using book_id in descending order (no timestamp column)."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            f"SELECT {BOOK_COLUMNS} FROM {TABLE_NAME} ORDER BY book_id DESC LIMIT ?",
            (int(limit),),
        ).fetchall()
    return _rows_to_dicts(rows)


def get_low_stock_books(threshold=LOW_STOCK_THRESHOLD, include_out_of_stock=True,
                        db_path=None):
    """Books at or below the low-stock threshold, lowest stock first."""
    minimum = 0 if include_out_of_stock else 1
    with get_connection(db_path) as conn:
        rows = conn.execute(
            f"""
            SELECT {BOOK_COLUMNS} FROM {TABLE_NAME}
            WHERE available_copies BETWEEN ? AND ?
            ORDER BY available_copies ASC, book_id ASC
            """,
            (minimum, int(threshold)),
        ).fetchall()
    return _rows_to_dicts(rows)


def get_stock_status_counts(threshold=LOW_STOCK_THRESHOLD, db_path=None):
    """Number of records that are out of stock, low stock and in stock."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            f"""
            SELECT
                COALESCE(SUM(CASE WHEN available_copies = 0 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN available_copies BETWEEN 1 AND ? THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN available_copies > ? THEN 1 ELSE 0 END), 0)
            FROM {TABLE_NAME}
            """,
            (int(threshold), int(threshold)),
        ).fetchone()
    return {"Out of Stock": row[0], "Low Stock": row[1], "In Stock": row[2]}


# ---------------------------------------------------------------------------
# Database status
# ---------------------------------------------------------------------------

def get_database_status(db_path=None):
    """Simple health information for the Database Status page."""
    path = _resolve(db_path)
    status = {
        "database_name": path.name,
        "file_exists": path.exists(),
        "connected": False,
        "table_name": TABLE_NAME,
        "table_exists": False,
        "record_count": 0,
        "total_copies": 0,
        "file_size_kb": round(path.stat().st_size / 1024, 1) if path.exists() else 0.0,
        "columns": [],
        "sqlite_version": sqlite3.sqlite_version,
        "error": None,
    }
    try:
        with get_connection(path) as conn:
            conn.execute("SELECT 1").fetchone()
            status["connected"] = True
            exists = conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?",
                (TABLE_NAME,),
            ).fetchone()
            status["table_exists"] = exists is not None
            if exists:
                status["record_count"] = conn.execute(
                    f"SELECT COUNT(*) FROM {TABLE_NAME}"
                ).fetchone()[0]
                status["total_copies"] = conn.execute(
                    f"SELECT COALESCE(SUM(available_copies), 0) FROM {TABLE_NAME}"
                ).fetchone()[0]
                status["columns"] = [
                    {
                        "Column": col["name"],
                        "Type": col["type"],
                        "Not Null": "Yes" if col["notnull"] else "No",
                        "Primary Key": "Yes" if col["pk"] else "No",
                    }
                    for col in conn.execute(f"PRAGMA table_info({TABLE_NAME})")
                ]
    except LibraryDatabaseError as exc:
        status["error"] = str(exc)
    return status
