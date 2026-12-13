# LIBRIX — Smart Library Management System

## Project Report

---

## 1. Title Page Information

| | |
|---|---|
| **Project Title** | LIBRIX — Smart Library Management System |
| **Course** | Skill Lab ____________________ |
| **Institution** | ABC Engineering College |
| **Department** | ____________________ |
| **Submitted by** | ____________________ (Name) |
| **Roll Number / Register Number** | ____________________ |
| **Class / Semester / Section** | ____________________ |
| **Guided by** | ____________________ (Faculty name and designation) |
| **Academic Year** | ____________________ |
| **Date of Submission** | ____________________ |

---

## 2. Abstract

Libraries in engineering colleges commonly track their book inventory in spreadsheets, which become error-prone and hard to analyse as collections grow. This project presents **LIBRIX**, a Smart Library Management System developed with Python, the Streamlit web framework and the SQLite relational database.

LIBRIX stores every book record persistently in a local database file (`library.db`) and offers five core functions:

- adding books through a validated form;
- viewing and searching all records;
- calculating total available copies;
- identifying the most available book;
- summarising inventory by category.

Beyond these, the system provides a dashboard, an analytics module, stock-level indicators and CSV export. All statistics are computed with SQL aggregate queries (`SUM`, `COUNT`, `GROUP BY`, `ORDER BY … LIMIT`) at the time of viewing, so the figures are always consistent with the stored data. The system follows modular design, uses parameterized queries to prevent SQL injection and is verified by 100 automated tests. The result is a lightweight, single-computer application that a librarian can install and run on Windows within minutes.

**Keywords:** Library Management, Inventory, Python, Streamlit, SQLite, SQL Aggregation, Data Visualization

---

## 3. Problem Statement

ABC Engineering College's library holds hundreds of books across six subject areas:

- Programming;
- Artificial Intelligence;
- Data Science;
- Mathematics;
- Electronics;
- Management.

Librarians currently record books manually in spreadsheets. As the collection grows, they find it difficult to:

1. Record new books consistently and without accidental duplicates.
2. View all available books and quickly find a particular title or author.
3. Identify which books have the highest stock.
4. Calculate the total number of available copies across the library.
5. Analyse how the inventory is distributed across categories.

A centralised application is needed that stores records reliably and produces these figures automatically.

---

## 4. Objectives

1. To design a normalised SQLite table that stores book records with appropriate integrity constraints.
2. To develop a form-based interface for adding books, with input validation and duplicate protection.
3. To display all records with case-insensitive search, category filtering and sorting.
4. To compute the total available copies (the sum of copies) separately from the number of book records.
5. To identify the book or books with the maximum available copies.
6. To produce a category-wise summary of records and copies using SQL `GROUP BY`, presented as a table and charts.
7. To present the system in a professional, responsive interface suitable for daily use and demonstration.
8. To verify correctness with automated tests run against a temporary database.

---

## 5. Existing System and Its Limitations

**Existing system:** book details are typed into spreadsheet files that are maintained by hand.

**Limitations:**

| Limitation | Effect |
|------------|--------|
| No data validation | Blank fields, negative counts and spelling variations are easily entered |
| No duplicate control | The same book can be recorded twice without notice |
| Manual calculations | Totals and category counts must be recalculated by hand or with fragile formulas |
| Poor searchability | Finding books by partial title or author is slow |
| No visual overview | Stock levels and category distribution are hard to see at a glance |
| File-level risk | Spreadsheets are easily overwritten, and different copies of the file drift apart |

---

## 6. Proposed System

LIBRIX replaces the spreadsheet with a database-backed web application that runs locally:

- **One source of truth:** every record lives in `library.db`, and every screen reads from it.
- **Validation at two levels:** the Python code validates input, and SQLite `CHECK` constraints protect the table even if the code is bypassed.
- **Automatic statistics:** totals, the most available book and category summaries are SQL queries, so they are always correct and up to date.
- **Search and export:** case-insensitive search and filters, plus CSV export for reporting.
- **Visual dashboard:** key figures, charts and low-stock alerts on one screen.

**Advantages:** accuracy, speed, consistency, no manual calculation and easy reporting.

---

## 7. System Requirements

### 7.1 Hardware Requirements

| Component | Minimum |
|-----------|---------|
| Processor | Any modern dual-core processor |
| RAM | 4 GB |
| Storage | About 500 MB free, for Python, the libraries and the project |
| Display | 1366 × 768 or higher (the layout adapts down to mobile widths) |

### 7.2 Software Requirements

| Component | Requirement |
|-----------|-------------|
| Operating system | Windows 10 or 11 (also runs on Linux and macOS) |
| Python | 3.11 or newer |
| Python packages | `streamlit`, `plotly`, `pandas`, `pytest` (see `requirements.txt`) |
| Database | SQLite, included with Python through the `sqlite3` module, with no separate installation |
| Browser | Any modern browser (Chrome, Edge or Firefox) |

---

## 8. Technology Stack

| Technology | Role in LIBRIX | Reason for choice |
|------------|----------------|-------------------|
| **Python** | Application language | Readable, widely taught, with a rich ecosystem |
| **Streamlit** | Web UI and page navigation | Builds interactive web apps in pure Python, with no separate front-end code |
| **SQLite (`sqlite3`)** | Persistent storage | A file-based database with no server or configuration, ideal for a single library computer |
| **Plotly** | Charts | Interactive charts with tooltips that match a dark theme |
| **Pandas** | CSV export | Reliable CSV generation |
| **pytest** | Automated testing | Simple test syntax, with temporary-directory fixtures |
| **venv** | Isolated environment | Keeps project packages separate from the system Python |

---

## 9. System Architecture

LIBRIX follows a simple **three-layer architecture**:

```
┌───────────────────────────────────────────────────────────────┐
│  PRESENTATION LAYER (Streamlit)                               │
│  app.py ── sidebar, theme, navigation                         │
│  app_pages/ Dashboard · Add Book · Book Inventory ·           │
│             Analytics · Database Status                       │
│  utils/ui.py (cards, tables, badges)   utils/charts.py (Plotly)│
├───────────────────────────────────────────────────────────────┤
│  LOGIC LAYER                                                  │
│  database.validate_book()  ── input validation                │
│  utils/helpers.py          ── stock status, %, CSV export     │
├───────────────────────────────────────────────────────────────┤
│  DATA LAYER                                                   │
│  database.py ── get_connection() context manager,             │
│                 parameterized SQL, aggregate queries          │
│  library.db  ── SQLite file, table "books"                    │
└───────────────────────────────────────────────────────────────┘
```

**Request flow (example: adding a book):**

1. The user fills in the Add Book form and clicks *Save*.
2. `add_book()` validates the input, then checks for a duplicate with a parameterized `SELECT`.
3. A parameterized `INSERT` stores the record. The connection commits and closes.
4. The page reruns, shows a success notice and resets the form. Every statistic is queried again, so the dashboard and the sidebar show the new totals immediately.

**Module responsibilities:**

| File | Responsibility |
|------|----------------|
| `app.py` | Page configuration, theme, automatic database initialisation, branded sidebar, navigation |
| `database.py` | Connection handling, schema creation, validation, insert, search, all statistics |
| `seed_data.py` | Optional sample data. Inserts only into an empty table. |
| `utils/helpers.py` | Pure functions: stock status, percentages, highest and lowest category, CSV bytes |
| `utils/ui.py` | Design system: CSS, icons, KPI cards, tables, badges, notices, empty states |
| `utils/charts.py` | Plotly figures in the LIBRIX style |
| `app_pages/*.py` | One file per screen |

---

## 10. Database Design

- **Database:** `library.db` (a SQLite 3 file in the project folder, created automatically).
- **Table:** `books` (one table, as specified).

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

**Design decisions:**

- `AUTOINCREMENT` guarantees that a `book_id` is never reused. This makes "recent additions" (`ORDER BY book_id DESC`) reliable without a timestamp column.
- The `CHECK` constraints enforce the business rules inside the database itself, so even a direct SQL insert cannot store a negative count or a blank title.
- The stock status (In, Low or Out of Stock) is **not** stored. It is calculated from `available_copies` when displayed, so it can never disagree with the data.

**SQL behind the five mandatory features:**

| Feature | Query (simplified) |
|---------|-------------------|
| Add Book | `INSERT INTO books (book_title, author_name, category, available_copies) VALUES (?, ?, ?, ?)` |
| View Books | `SELECT … FROM books WHERE casefold(book_title) LIKE ? ESCAPE '\' AND casefold(author_name) LIKE ? ESCAPE '\' AND category IN (?, …) ORDER BY available_copies DESC, book_id ASC` |
| Total Books | `SELECT COALESCE(SUM(available_copies), 0) FROM books` and `SELECT COUNT(*) FROM books` |
| Most Available Book | `SELECT … FROM books ORDER BY available_copies DESC, book_id ASC LIMIT 1`, then `WHERE available_copies = ?` to list ties |
| Category Summary | `SELECT category, COUNT(*), COALESCE(SUM(available_copies), 0) FROM books GROUP BY category` |

`COALESCE(…, 0)` makes the totals return 0 instead of `NULL` on an empty table.

---

## 11. Database Table Description

| Column | Data Type | Constraints | Description | Example |
|--------|-----------|-------------|-------------|---------|
| `book_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique identifier assigned by SQLite | 1 |
| `book_title` | TEXT | NOT NULL, not blank | Title of the book | Python Crash Course |
| `author_name` | TEXT | NOT NULL, not blank | Author's name | Eric Matthes |
| `category` | TEXT | NOT NULL, one of 6 values | Subject category | Programming |
| `available_copies` | INTEGER | NOT NULL, ≥ 0 | Number of copies currently available | 18 |

---

## 12. Functional Requirements

| ID | Requirement |
|----|-------------|
| FR1 | The system shall create `library.db` and the `books` table automatically on start-up. |
| FR2 | The system shall allow a librarian to add a book with title, author, category and available copies. |
| FR3 | The system shall reject an empty title or author, a missing or invalid category, and negative or non-integer copies, with clear messages. |
| FR4 | The system shall warn about a record with the same title, author and category, while still allowing a deliberate separate record (for example, another edition). |
| FR5 | The system shall display all books with Book ID, Title, Author, Category and Available Copies. |
| FR6 | The system shall support case-insensitive search by title and author, filtering by category and sorting by available copies. |
| FR7 | The system shall display total available copies (the sum) and the number of unique records. |
| FR8 | The system shall display the book or books with the maximum available copies. |
| FR9 | The system shall display a category-wise summary of record counts and total copies, as a table and charts. |
| FR10 | The system shall export the inventory as a CSV file. |
| FR11 | The system shall handle an empty database without errors. |
| FR12 | The system shall keep all records after the application is restarted. |

---

## 13. Feature Implementation Details

### 13.1 Add Book (Feature 1)

`app_pages/2_Add_Book.py` uses a Streamlit form with these fields:

- two text inputs, for the title and the author;
- a category select box with no default, so the librarian must choose one;
- a number input for the copies, limited to 0–100,000 whole numbers;
- a checkbox for "add as a separate record".

On submission, `database.add_book()` does the following:

1. It validates the input with `validate_book()`, which strips extra spaces and checks every rule.
2. It looks for an existing book with the same title, author and category, ignoring letter case.
3. It inserts the record with a parameterized query.

The outcome depends on the result:

- **Success:** a green notice shows the new Book ID. The form is replaced with a new, empty one through a counter in its key. This also prevents an accidental double submission.
- **Validation error:** a red notice explains what to fix.
- **Duplicate:** an amber notice names the existing record.

The *Live inventory* cards beside the form update immediately.

### 13.2 View Books (Feature 2)

`app_pages/3_Book_Inventory.py` calls `database.search_books()`, which builds one SQL query from the filters:

- `casefold(column) LIKE ? ESCAPE '\'` for the title and author. `casefold` is a small SQL function the app registers on every connection (Python's Unicode case folding), so matching ignores letter case in any language. User text is escaped, so `%` and `_` are matched literally.
- `category IN (?, …)` for the chosen categories.
- An `ORDER BY` clause chosen from a fixed list of five sort options.

The page shows the number of matching records and their total copies. The results appear in a styled table with:

- a colour dot for each category;
- a copies bar;
- a stock-status pill.

When the library is empty, or nothing matches, an empty-state message is shown.

### 13.3 Total Books (Feature 3)

`get_total_copies()` runs `SUM(available_copies)`, and `get_total_records()` runs `COUNT(*)`. They are always shown with separate labels, "Total available copies" and "Unique book records", on the Dashboard, the Analytics page, the Add Book page and in the sidebar.

### 13.4 Most Available Book (Feature 4)

`get_most_available_book()` uses `ORDER BY available_copies DESC, book_id ASC LIMIT 1`. `get_most_available_books()` then returns every book with that same count, so ties are shown on the Dashboard card ("Tied at N copies: also …"). An empty database returns `None` or an empty list, and the Dashboard shows its empty state instead.

### 13.5 Category Summary (Feature 5)

`get_category_summary()` runs a `GROUP BY category` query that returns each category's record count and total copies. The Analytics page shows this in four ways:

- a summary table with each category's percentage share and a total row;
- a bar chart of copies by category;
- a donut chart of the percentage shares;
- a note listing any categories that have no books yet.

Each category keeps the same colour in every chart.

### 13.6 Additional Features

- **Dashboard:** arranged so that the most important information is visible first.
  - A header with a plain-language summary sentence and a stock health panel. The panel shows the percentage of titles in stock and a stacked bar of In, Low and Out of Stock.
  - Four statistics cards, with *Total copies* highlighted.
  - The most available book, with its share of all copies and its lead over the next book.
  - A category donut chart with a one-line takeaway and a legend of titles, copies and share.
  - Comparison bars for the top 5 books.
  - The rest of the dashboard:
    - recent additions (`ORDER BY book_id DESC LIMIT 5`);
    - a low-stock overview.
- **Insights:** the highest-stock category, the lowest-stock category (ignoring categories with zero copies) and the average copies per record. If the total is zero, percentages are 0 rather than causing a division error.
- **Stock indicators:**
  - Out of Stock (0 copies);
  - Low Stock (1–5 copies, an application-defined threshold);
  - In Stock (more than 5 copies).
- **CSV export:** the full inventory and the filtered results. The files are UTF-8 with a byte-order mark for Excel. The filtered-results button is disabled when there are no results.
- **Remove Book:** on the Book Inventory page the librarian picks a book from an "ID · Title · Author" list, sees its details and a warning that removal is permanent, and must tick a confirmation box before the Remove button is enabled. `database.remove_book()` checks that the ID is a positive whole number and runs `DELETE FROM books WHERE book_id = ?` in its own transaction. It returns `False` if the book was already removed, and the page then shows a clear message instead of an error. Each remove section can delete only once, so a double click cannot remove two books. Because `book_id` uses `AUTOINCREMENT`, a removed ID is never given to a new book.
- **Database Status:**
  - database name, connection status, table name and status;
  - record count, total copies, file size and SQLite version;
  - the table structure from `PRAGMA table_info` and the `CREATE TABLE` statement;
  - a sample-data loader that works only when the table is empty.

### 13.7 Reliability and Security

- **Connections:** a `get_connection()` context manager commits on success, rolls back on error and always closes the connection.
- **Duplicates under load:** the duplicate check and the `INSERT` run inside one `BEGIN IMMEDIATE` transaction. Each Add Book form can be saved only once, so a double-click cannot create two records.
- **Matching rules:** titles and authors are normalised before saving. Extra spaces are collapsed, and comparisons ignore letter case in any language, using a `casefold()` function registered with SQLite.
- **SQL injection:** every value is passed through `?` placeholders. Column names and sort orders come only from fixed constants in the code. A test stores the title `x'); DROP TABLE books; --` and confirms that the table survives.
- **Connection errors:** errors are converted to a friendly `LibraryDatabaseError`. If the database cannot be opened at start-up, or fails while a page is open (for example, because it is locked), `app.py` shows a message instead of crashing.
- **HTML injection:** all database text shown in custom HTML is escaped with `html.escape`.
- **Session state:** it is used only for the form-reset counter and the one-time success message. No records are kept in session state.

### 13.8 UI/UX Design System

The interface uses a consistent design system defined in `utils/ui.py`:

- **Colours:**
  - a dark navy background (`#0A0E1F`) with card surfaces of `#121933`;
  - violet (`#8B5CF6`) and electric-blue (`#3B82F6`) accents, used sparingly in gradients.
- **Typography:** *Plus Jakarta Sans* for headings and *Inter* for body text, falling back to *Segoe UI* on Windows when offline.
- **Components:**
  - KPI cards of identical height with tinted icon tiles, a coloured accent line and, where useful, a progress meter;
  - a highlighted "most available" card;
  - list cards with hover states;
  - styled tables with sticky headers;
  - category colour dots and badges, and stock-status pills;
  - notice banners (success, error, warning and info);
  - dashed empty states with an icon and guidance.
- **Icons:** Lucide-style inline SVG line icons in the page content, and Material Symbols in the sidebar navigation.
- **Charts:**
  - a donut chart with a centre total and an HTML legend;
  - horizontal bars, so that category names stay readable;
  - transparent backgrounds and subtle grid lines;
  - rounded bar ends and value labels;
  - custom tooltips;
  - one fixed colour per category, which was checked for colour-vision-deficiency separation against the dark surface.
- **Responsiveness:** columns stack on narrow screens, the sidebar collapses, the tables scroll horizontally and compact lists hide their badges.

These refinements came from two passes of the UI/UX design audit (see `docs/prompts_used.md`, Prompt 5). In each pass, every page was opened in a real browser, screenshotted and corrected. The second pass checked a 1280 px laptop screen as well as a 400 px phone screen. It added:

- progress meters on the KPI cards;
- HTML legends beside the donut charts;
- horizontal category bars;
- a fixed-width inventory table that fits a laptop screen;
- a "Before you save" guidance card and a toast notification;
- focus rings on inputs.

---

## 14. Screenshots

*Insert your own screenshots below, captured from the running application. See the checklist in README.md, section 14.*

**Figure 1:** Database Status page showing that the SQLite database was created successfully

`[ Insert screenshot here ]`

**Figure 2:** Add Book page showing the "Book added successfully" notification

`[ Insert screenshot here ]`

**Figure 3:** Book Inventory page (view records)

`[ Insert screenshot here ]`

**Figure 4:** Dashboard summary: total available copies, unique records and most available book

`[ Insert screenshot here ]`

**Figure 5:** Analytics page: category summary table, charts and stock status

`[ Insert screenshot here ]`

**Figure 6 (optional):** Automated test results in PowerShell (`python -m pytest -v`)

`[ Insert screenshot here ]`

---

## 15. Testing Performed

Testing was carried out at four levels. Full details are in `docs/testing_report.md`, and the functional audit is in `docs/audit_report.md`.

1. **Unit and integration tests of the data layer** (`tests/test_database.py`, 51 test cases). They cover:
   - creating the database and the table, including the schema;
   - inserting, retrieving and persisting records;
   - SUM versus COUNT, the most available book (including ties) and category aggregation;
   - the empty database, negative copies (at both the validation and the constraint level), zero copies and eight invalid inputs;
   - duplicates, case-insensitive search, wildcard and SQL-injection safety, CSV export, sample data and the database status report;
   - Remove Book, including invalid and injection-style IDs, recalculated statistics and IDs that are never reused.
2. **Application tests** (`tests/test_app_pages.py`, 20 test cases). Using Streamlit's `AppTest`, they run each of the five pages against an empty database and against sample data. They also submit the Add Book form with valid input and with an empty title, compare the dashboard with direct SQLite queries, and run the Remove Book flow (confirmation, success, stale selection, last book and empty database).
3. **Functional audit** (`tests/test_audit.py`, 29 test cases), written for the strict audit prompt. Ten of these failed on the first run. That revealed nine real weaknesses, which were then fixed, and one test that was too strict, which was corrected. See `docs/audit_report.md`.
4. **Manual browser testing** of the running app. It checked:
   - the start-up and creation of `library.db`;
   - the empty states;
   - validation, success and duplicate messages;
   - the sample-data script;
   - persistence after a restart;
   - CSV download;
   - opening pages by direct URL;
   - the layout on a mobile-width screen.

Every test uses a temporary database, so `library.db` is never affected.

---

## 16. Results

### 16.1 Test Results

- **Automated tests:** all 100 passed on Python 3.11 and Python 3.13 (run during development in a Linux environment).
- **Manual browser tests:** all 14 passed, including re-checks after the second design pass and the functional-audit restart test. One of them (opening a page by direct URL) initially failed and passed after the pages folder was renamed, as recorded in the testing report.

*Re-run `python -m pytest -v` on your Windows computer and attach the output as evidence.*

### 16.2 Requirement Checklist (Final Quality Audit)

| Requirement | Implementation Location | Verification Method | Status |
|-------------|------------------------|---------------------|--------|
| Python + Streamlit + SQLite (`sqlite3`) only | `requirements.txt`, `database.py` | Code review | Met |
| `library.db` created automatically | `app.py` → `database.init_db()` | MT01, TC01, TC30–34 | Met |
| `books` table with required columns and constraints | `database.CREATE_TABLE_SQL` | TC02, TC09b | Met |
| Separate database module, context-managed connections | `database.py` → `get_connection()` | Code review, TC29 | Met |
| Parameterized SQL everywhere | `database.py` | TC23 (injection test) | Met |
| F1 Add Book with validation, success notice, form reset | `app_pages/2_Add_Book.py`, `database.add_book()` | TC03, TC13–21, TC40–41, MT03–05 | Met |
| Duplicate protection that still allows editions | `database.find_duplicate()`, checkbox | TC21, MT05 | Met |
| F2 View Books with search, filter, sort, count, empty state | `app_pages/3_Book_Inventory.py`, `database.search_books()` | TC04, TC22, MT02 | Met |
| F3 Total Books (SUM) and unique records (COUNT) | `get_total_copies()`, `get_total_records()`, Dashboard | TC05 | Met |
| F4 Most Available Book with ties and empty state | `get_most_available_book(s)()`, Dashboard | TC06, TC06b, TC08 | Met |
| F5 Category Summary (GROUP BY) as table and charts | `get_category_summary()`, Analytics | TC07, TC35–39 | Met |
| Dashboard (KPIs, top 5, recent, low stock) | `app_pages/1_Dashboard.py` | TC24, TC30/35, screenshots | Met |
| Analytics insights and zero-total safety | `app_pages/4_Analytics.py`, `utils/helpers.py` | TC10b, TC25 | Met |
| Stock indicators (calculated, not stored) | `utils/helpers.stock_status()` | TC10a, TC24 | Met |
| CSV export of real records | `utils/helpers.books_to_csv_bytes()`, Inventory | TC26, MT08 | Met |
| Remove Book with confirmation (improvement prompt) | `database.remove_book()`, `app_pages/3_Book_Inventory.py` | TC44–TC61, MT15 | Met |
| Database Status page | `app_pages/5_Database_Status.py` | TC28, TC34/39 | Met |
| Persistence after restart | SQLite file storage | TC11, TC12, MT07 | Met |
| Sample data, safe to repeat | `seed_data.py`, Database Status button | TC27, MT06 | Met |
| Empty database handled | All pages | TC08, TC30–34, MT02 | Met |
| Premium, responsive UI and working navigation | `utils/ui.py`, `utils/charts.py`, `app.py` | Browser screenshots, MT09, MT10 | Met |
| Strict functional audit (persistence, SUM/COUNT, GROUP BY, negatives, parameters, duplicates, live figures) | `tests/test_audit.py`, `docs/audit_report.md` | 29 audit tests and a browser restart test (MT13) | Met (after 6 fixes) |
| Tests use a temporary database | `tests/` (`tmp_path`, monkeypatched path) | Code review | Met |
| README, report, prompts and testing report | `README.md`, `docs/` | Review | Met |
| PowerShell-compatible commands | README sections 8–13 | Commands use standard Windows `venv` paths; not run on Windows by the developer | Met (please confirm on your PC) |
| Five screenshot evidence items capturable | README section 14 | Each screen verified in the browser | Met (screenshots to be captured by the student) |

---

## 17. Learning Outcomes

Through this project, the following skills were developed:

1. Designing a relational table with suitable data types and integrity constraints.
2. Writing SQL aggregate queries (`SUM`, `COUNT`, `GROUP BY`, `ORDER BY … LIMIT`) and understanding the difference between counting rows and summing values.
3. Preventing SQL injection with parameterized queries, and managing database connections safely with context managers.
4. Building a multi-page web application in Python with Streamlit, including forms, session state and navigation.
5. Applying UI/UX principles: visual hierarchy, consistent spacing, colour systems, accessible chart colours, empty states and responsive layout.
6. Writing automated tests with pytest and temporary databases, and testing a UI with Streamlit's AppTest.
7. Using prompt engineering to direct an AI assistant: role prompting, explicit constraints, worked examples and phased workflows. This included documenting the prompts honestly.

---

## 18. Future Enhancements

- Issue and return of books, with student and due-date tracking (would require additional tables).
- Editing records, with an audit history.
- Librarian login and role-based permissions.
- ISBN lookup and barcode or QR scanning.
- A configurable low-stock threshold with notifications.
- Bulk import from existing spreadsheets (CSV or Excel).
- Multi-user deployment on the college network.

---

## 19. Conclusion

LIBRIX meets the stated objectives. It stores the library's books in a properly constrained SQLite database and implements all five mandatory features:

- adding books;
- viewing records;
- total available copies;
- the most available book;
- the category summary.

The dashboard, analytics, search, stock indicators and export features make it practical for day-to-day use. Every statistic is computed from live SQL queries, the code is modular and readable, and the behaviour is confirmed by automated and manual testing. The project shows that a small, well-structured Python application can replace error-prone spreadsheet processes with a reliable and pleasant tool for library staff.

---

## Appendix A. Prompt Engineering Summary

LIBRIX was built with an AI coding assistant directed by prompts. The exact text of every prompt is in `docs/prompts_used.md`, and the master prompt is reproduced word for word in `docs/master_prompt.md`. This appendix summarises how each prompt shaped the project.

| # | Prompt | How it was sent | What it produced |
|---|--------|-----------------|------------------|
| 1 | Requirements (master prompt, Parts 1 and 4, Phase 1) | One detailed message | Requirement analysis and implementation plan |
| 2 | Database design (master prompt, Part 3 and Phase 2) | Same message as 1 | The `books` table, its `CHECK` constraints and the SQL for the five mandatory features |
| 3 | Code generation (master prompt, Parts 4, 5, 7, 8, 10 and Phase 3) | Same message as 1 | The modular Streamlit application and all five pages |
| 4 | UI/UX design audit | Separate message, sent twice | Visual fixes checked in screenshots at 1440 px, 1280 px and phone width |
| 5 | Dashboard first impression | Separate message | The redesigned dashboard, with every figure taken from SQLite |
| 6 | Strict functional audit | Separate message | 29 audit tests; 10 failed at first and led to real fixes (see `docs/audit_report.md`) |
| 7 | Strict college evaluator (100-mark rubric) | Separate message | A fresh-install check of the delivered zip and corrections to outdated SQL in the documentation |
| 8 | Add a Remove Book feature | Separate message | `database.remove_book()`, a confirmed remove section on Book Inventory, and 25 new tests (100 in total) |

Prompts 1 to 3 were sections of one master prompt rather than three separate messages. This is stated openly in `docs/prompts_used.md`, which quotes the exact text of each section.
