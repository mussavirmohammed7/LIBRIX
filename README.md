# LIBRIX — Smart Library Management System

> *Every Book. Every Record. One Intelligent Library.*

LIBRIX is a library inventory management application for **ABC Engineering College**, built with **Python**, **Streamlit** and **SQLite**. It replaces spreadsheet-based record keeping with a single, persistent database and a modern dashboard for librarians.

---

**Course:** Skill Lab, Department of Computer Science & Engineering, Ramaiah Institute of Technology, Bangalore

| Team member | USN |
|-------------|-----|
| Mussavir Mohammed Bharpet | 1MS25CS108 |
| Lakshya Sharma | 1MS25CS091 |
| Meghna M Nambiar | 1MS25CS102 |

---

## 1. Project Overview

LIBRIX lets a librarian add books, browse and search the full inventory, and see live statistics such as total available copies, the most available book and a category-wise inventory summary. Every number shown in the application is calculated with SQL from the local `library.db` database at the moment the page is opened. Nothing is hard-coded or kept only in memory.

## 2. Problem Statement

The ABC Engineering College library holds hundreds of books across Programming, Artificial Intelligence, Data Science, Mathematics, Electronics and Management. Records are currently maintained manually in spreadsheets. As the collection grows, it becomes difficult to record new books, see what is available, identify the highest-stock titles, calculate total available copies and understand how inventory is distributed across categories.

## 3. Objectives

1. Store every book record persistently in a local SQLite database (`library.db`).
2. Provide a validated form for adding new books.
3. Display, search, filter and sort all records.
4. Calculate total available copies (sum of copies) and the number of unique records.
5. Identify the book with the highest available copies.
6. Summarise inventory category-wise using SQL `GROUP BY`.
7. Present all of this in a polished, professional interface that is easy to demonstrate.

## 4. Features Implemented

### Mandatory features

| # | Feature | Where | How it works |
|---|---------|-------|--------------|
| 1 | **Add Book** | Add Book page | Validated form, parameterized `INSERT`, success notification, form resets after saving |
| 2 | **View Books** | Book Inventory page | `SELECT` with case-insensitive title/author search, category filter and sorting |
| 3 | **Total Books** | Dashboard, Analytics, sidebar | `SUM(available_copies)` for total copies; `COUNT(*)` shown separately as unique records |
| 4 | **Most Available Book** | Dashboard | `ORDER BY available_copies DESC LIMIT 1`; all books tied at the maximum are listed |
| 5 | **Category Summary** | Analytics (table + bar + donut), Dashboard (donut) | `GROUP BY category` with `COUNT(*)` and `SUM(available_copies)` |

### Additional features

- **Professional dashboard**: a plain-language summary header with a stock-health bar, statistics cards (total copies highlighted), the most available book with its share and lead, a category donut with a takeaway and legend, the top 5 books with comparison bars, recent additions and a low-stock overview.
- **Advanced search**: case-insensitive title and author search, multi-category filter, stock-status filter and five sort orders.
- **Inventory insights**: highest-stock category, lowest-stock category (ignoring categories with zero copies), percentage share per category, top 5 books and a stock-status chart. A zero total inventory is handled safely.
- **Recent additions**: latest records by `book_id DESC`. The schema has no timestamp column, as required.
- **Stock indicators**: these are calculated display labels and are not stored in the database.
  - **Out of Stock**: 0 copies.
  - **Low Stock**: 1 to 5 copies (an application-defined threshold).
  - **In Stock**: more than 5 copies.
- **CSV export**: download the full inventory or the filtered results. Files are UTF-8 with a byte-order mark, so they open correctly in Excel.
- **Duplicate protection**: a book with the same title, author and category (ignoring case and extra spaces) is blocked. A checkbox allows deliberately adding another edition as a separate record.
- **Remove Book**: on the Book Inventory page, pick a book from an "ID · Title · Author" list, check its details and tick a confirmation box before the Remove button is enabled. The record is deleted with a parameterized `DELETE FROM books WHERE book_id = ?`, and every total, chart and the sidebar update immediately. Removed IDs are never reused.
- **Database Status page**: shows the database name, connection status, table name, record count, table structure and the `CREATE TABLE` statement. It also has a safe sample-data loader.

## 5. Technology Stack

| Layer | Technology |
|-------|------------|
| Language | Python 3.11+ (tested on 3.11, 3.13 and 3.14.7; the full suite also ran on Windows) |
| Application framework / UI | Streamlit |
| Database | SQLite via Python's built-in `sqlite3` module |
| Charts | Plotly |
| Data handling | Pandas (CSV export only) |
| Testing | pytest and Streamlit `AppTest` |
| Environment | Python virtual environment (`venv`) |

## 6. Project Folder Structure

```
LIBRIX/
├── app.py                    # Entry point: page config, theme, DB init, sidebar, navigation
├── database.py               # All SQLite code: connection, schema, inserts, queries, statistics
├── seed_data.py              # Optional sample data (only loads into an empty database)
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml           # Dark theme base colours
├── app_pages/
│   ├── 1_Dashboard.py
│   ├── 2_Add_Book.py
│   ├── 3_Book_Inventory.py
│   ├── 4_Analytics.py
│   └── 5_Database_Status.py
├── utils/
│   ├── __init__.py
│   ├── helpers.py            # Stock status, CSV export, percentages (no UI code)
│   ├── ui.py                 # Design system: CSS, icons, cards, tables, notices
│   └── charts.py             # Plotly charts in the LIBRIX style
├── assets/
│   └── logo.png              # Browser tab icon
├── tests/
│   ├── conftest.py
│   ├── test_database.py      # 51 database / helper tests
│   ├── test_app_pages.py     # 20 page smoke tests, form tests and Remove Book tests
│   └── test_audit.py         # 29 functional-audit tests
├── docs/
│   ├── project_report.md
│   ├── prompts_used.md
│   ├── master_prompt.md
│   ├── audit_report.md
│   ├── testing_report.md
|   └── screenshots/
└── library.db                # Created automatically the first time the app runs
```

> **Upgrading from an earlier copy:** if you already ran an earlier version of LIBRIX, delete `library.db` once (see section 12) so that the table is re-created with the stricter whole-number rule.

> **Design decision:** the pages folder is called `app_pages/` rather than `pages/`. LIBRIX draws its own branded sidebar with `st.navigation`. If the folder were named `pages/`, Streamlit would also apply its older automatic page discovery, and opening a page URL directly on a freshly started server would skip the theme and sidebar. We hit this during testing, and renaming the folder fixed it.

## 7. Database Schema

Database file: **`library.db`**. Table: **`books`**.

| Column | Type | Constraints |
|--------|------|-------------|
| `book_id` | INTEGER | PRIMARY KEY AUTOINCREMENT |
| `book_title` | TEXT | NOT NULL, must not be blank |
| `author_name` | TEXT | NOT NULL, must not be blank |
| `category` | TEXT | NOT NULL, must be one of the six categories |
| `available_copies` | INTEGER | NOT NULL, must be a whole number (`typeof = 'integer'`), `CHECK (available_copies >= 0)` |

```sql
CREATE TABLE IF NOT EXISTS books (
    book_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    book_title       TEXT    NOT NULL CHECK (length(trim(book_title)) > 0),
    author_name      TEXT    NOT NULL CHECK (length(trim(author_name)) > 0),
    category         TEXT    NOT NULL CHECK (category IN ('Programming', 'Artificial Intelligence',
                         'Data Science', 'Mathematics', 'Electronics', 'Management')),
    available_copies INTEGER NOT NULL CHECK (typeof(available_copies) = 'integer'
                                             AND available_copies >= 0)
);
```

The table is created automatically when the app starts. Every query uses `?` placeholders (parameterized SQL), and each connection is opened and closed by a context manager in `database.py`.

## 8. Installation Instructions (Windows PowerShell)

**Prerequisite:** Python 3.11 or newer from [python.org](https://www.python.org/downloads/). During installation, tick **"Add python.exe to PATH"**. Check it in PowerShell:

```powershell
python --version
```

Open PowerShell in the folder that contains `LIBRIX`. For example, extract the zip to `Documents`, then run:

```powershell
cd $HOME\Documents\LIBRIX
```

## 9. Virtual Environment Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

When the environment is active, the prompt starts with `(.venv)`.

If PowerShell says *"running scripts is disabled on this system"*, allow scripts for this window only and then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 10. Dependency Installation

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 11. Running the Application

```powershell
python -m streamlit run app.py
```

The app opens in your browser at **http://localhost:8501**. The first time a page loads, LIBRIX creates `library.db` and the `books` table in the project folder. To stop the app, press `Ctrl + C` in PowerShell.

Records are saved in `library.db`, so they are still there after you stop and restart the app.

## 12. Sample Data

LIBRIX starts with an **empty** library. It never inserts sample data automatically. There are two safe ways to load the 17 sample books, which cover all six categories and include in-stock, low-stock and out-of-stock examples:

- **In the app:** open **Database Status** and click **Load sample books**. The button only works when the library is empty.
- **From PowerShell**, with the virtual environment active:

  ```powershell
  python seed_data.py
  ```

Running the seed script again does nothing if the table already has books, so it never creates duplicates.

**Starting again with an empty database:** stop the app with `Ctrl + C`, then delete the file. A new, empty `library.db` is created the next time the app runs.

```powershell
Remove-Item .\library.db
python -m streamlit run app.py
```

## 13. Testing

The tests use temporary database files, so your real `library.db` is never touched.

```powershell
python -m pytest -v
```

The project has 100 automated tests:

- **`tests/test_database.py` (51 tests)** covers:
  - creating the database and the table, including the schema;
  - inserting, retrieving and persisting records;
  - total copies, the most available book (including ties) and category aggregation;
  - the empty database, negative copies, zero copies and input validation;
  - duplicates, search, SQL-injection safety, CSV export, sample data and database status;
  - Remove Book: deleting exactly one record, persistence, missing IDs, same-title records, recalculated totals, most available book and category summary, removing the last book, zero-copy books, eight invalid IDs (including `"1 OR 1=1"`) and IDs never being reused.
- **`tests/test_app_pages.py` (20 tests)** opens all five pages headlessly with an empty database and with sample data. It also submits the Add Book form, both with valid input and with an empty title, and checks that the dashboard figures match direct SQLite queries. Six Remove Book tests check that the button stays disabled until confirmed, that a confirmed removal deletes the record and shows the success notice, a stale selection, removing the last book, the empty database and the dashboard after a removal.
- **`tests/test_audit.py` (29 tests)** is the functional audit. It checks:
  - persistence across a real process restart;
  - SUM against COUNT, compared with values read straight from the database;
  - the most available book against a brute-force check;
  - that GROUP BY is actually executed;
  - empty pages;
  - negative and non-integer copies, rejected even by raw SQL;
  - that SQL text never contains user input;
  - duplicate submissions;
  - that dashboard figures follow direct database changes;
  - database errors while a page is open.

  See [docs/audit_report.md](docs/audit_report.md).

Latest run on Windows (PowerShell, Python 3.14.7): **75 passed in 14.85 s**. The screenshot is in section 14.

See [docs/testing_report.md](docs/testing_report.md) for the full test-case table and results.

## 14. Screenshots

The college requires the first five pieces of evidence below. All screenshots were taken on Windows after loading the 17 sample books. The image files are in `docs/screenshots/`.

### Required evidence

**1. SQLite database successfully created.** The Database Status page shows `library.db` connected, the `books` table created and its structure.

![Database Status page](docs/screenshots/02_database_status.png)

The `CREATE TABLE` statement that LIBRIX runs at start-up, with all constraints:

![Schema definition](docs/screenshots/03_schema_definition.png)

**2. Record added successfully.** The Add Book form is saved directly to `library.db`, and the green success banner confirms the new Book ID.

![Add Book form](docs/screenshots/04_add_book_form.png)

![Record added successfully](docs/screenshots/04_record_added.png)

**3. View records page.** Book Inventory lists every record from SQLite, with title and author search, category and stock filters, sorting, CSV export and stock-status labels.

![Book Inventory page](docs/screenshots/05_book_inventory.png)

**4. Summary calculation.** The Dashboard shows total available copies (`SUM`) of 178, unique book records (`COUNT`) of 17, and the most available book.

![Dashboard summary](docs/screenshots/06_dashboard_summary.png)

**5. Category / status summary.** The Analytics page groups the inventory by category with `GROUP BY`, showing records, total copies and share of copies, followed by the charts.

![Category summary table](docs/screenshots/07_category_summary_table.png)

![Analytics charts](docs/screenshots/08_analytics_charts.png)

### Setup and testing

Virtual environment, dependency installation and launch in PowerShell:

![Setup and launch](docs/screenshots/01_setup_and_launch.png)

Automated tests (`python -m pytest -v`), 100 passed (middle of the output omitted):

![pytest results](docs/screenshots/09_pytest_results.png)


## 15. Future Scope

- Book issue and return tracking with student records (would need additional tables).
- Editing records, with an audit trail.
- Librarian login and role-based access.
- ISBN lookup to fill in book details automatically.
- Barcode or QR-code scanning at the issue desk.
- Configurable low-stock threshold and email alerts.
- Import of existing spreadsheet records from CSV.

## 16. Conclusion

LIBRIX meets the five mandatory requirements on top of a properly constrained SQLite database:

- adding books;
- viewing records;
- total copies;
- the most available book;
- the category summary.

It also adds the dashboard, analytics, search, stock indicators and CSV export that a real library would use day to day. The code is split into small, readable modules, every statistic comes from live SQL queries, and the behaviour is covered by automated tests.
