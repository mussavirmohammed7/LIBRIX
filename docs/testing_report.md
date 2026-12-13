# LIBRIX — Testing Report

## 1. Scope

This report covers two kinds of testing:

- **Automated testing** of the database layer (`database.py`), the helper functions (`utils/helpers.py`), the sample-data script (`seed_data.py`) and all five Streamlit pages.
- **Manual / browser testing** of the running application.

Every result marked **Pass** below was produced by actually executing the test. No result was assumed.

## 2. Test Environment

| Item | Value |
|------|-------|
| Where the tests were executed | A Linux development container used while building the project |
| Python versions | 3.11.18 and 3.13.18 (the full suite was run on both) |
| Streamlit | 1.68.0 |
| Plotly | 7.2.0 |
| Pandas | 3.1.2 (Python 3.11) and 3.0.5 (Python 3.13) |
| pytest | 9.x |
| Test database | A temporary file per test, created by pytest's `tmp_path`. The real `library.db` is never used. |

> **Note for submission:** these runs were done on Linux, not Windows. The project uses only cross-platform Python and SQLite features, and all commands in the README are PowerShell commands. Before submitting, re-run `python -m pytest -v` on your Windows computer and capture the PowerShell output as screenshot evidence. If your results differ, update the "Actual Output" column below.

## 3. How to Run the Tests (Windows PowerShell)

```powershell
cd $HOME\Documents\LIBRIX
.\.venv\Scripts\Activate.ps1
python -m pytest -v
```

## 4. Automated Test Summary

```
100 passed  (on both Python 3.13 and Python 3.11)
```

The suite is split into three files:

- **`tests/test_database.py`** has 51 test cases: 37 test functions, two of which are parameterized 8 ways (TC01–TC29 and the Remove Book tests TC44–TC55).
- **`tests/test_app_pages.py`** has 20 test cases (TC30–TC43 and the Remove Book tests TC56–TC61).
- **`tests/test_audit.py`** has 29 functional-audit test cases (AUD-01 to AUD-11). On the first run, 19 passed and 10 failed. After the fixes listed in section 9, all 29 pass. The full audit table is in [audit_report.md](audit_report.md).

## 5. Mandatory Test Cases (Part 9 requirements)

| Test Case ID | Test Description | Input | Expected Output | Actual Output | Status |
|---|---|---|---|---|---|
| TC01 | Database creation | `init_db()` on a path that does not exist | Database file is created | File exists after the call | Pass |
| TC02 | Table creation and schema | `PRAGMA table_info(books)` after `init_db()` | 5 columns in order. `book_id` is an INTEGER primary key. The other columns have the required types and are NOT NULL. | Column names, types, NOT NULL flags and primary key matched | Pass |
| TC03 | Successful book insertion | `add_book("  Python Crash Course ", "Eric Matthes", "Programming", 10)` | Returns ID 1. The record is stored with surrounding whitespace removed from the title. | ID 1 returned, and the stored row matched exactly | Pass |
| TC04 | Retrieval of all books | 3 books inserted, then `get_all_books()` | All 3 records returned in ID order | `["Book A", "Book B", "Book C"]` | Pass |
| TC05 | Total available copies calculation | Copies 10, 20 and 15 | `get_total_copies()` returns 45 (a SUM). `get_total_records()` returns 3. | 45 and 3 | Pass |
| TC06 | Most available book | Copies 10, 20 and 15 | Book B with 20 copies | Book B, 20 | Pass |
| TC06b | Most available book with a tie | Copies 20, 20 and 5 | Both tied books listed. The single pick is the lowest ID. | `["Book A", "Book B"]`, single pick Book A | Pass |
| TC07 | Category-wise aggregation | Programming 10 + 5, Mathematics 7 | Programming: 2 records, 15 copies. Mathematics: 1 record, 7 copies. 2 categories in total. | Matched | Pass |
| TC08 | Empty database handling | No records | Every statistic returns 0, `None` or an empty list without crashing | All functions returned safe empty values | Pass |
| TC09a | Negative copies rejected by validation | `available_copies = -1` | `ValueError` saying "cannot be negative", and no row inserted | Error raised, 0 records | Pass |
| TC09b | Negative copies rejected by the database itself | Direct SQL `INSERT` with -5 | `sqlite3.IntegrityError` from the CHECK constraint | IntegrityError raised | Pass |
| TC10a | Books with zero copies | One book with 0 copies and one with 6 | 2 records stored. Total copies = 6. The 0-copy book is "Out of Stock" and appears in the low-stock list. | Matched | Pass |
| TC10b | Only zero-copy books | One book with 0 copies | Percentages are 0.0 with no division error. Highest and lowest category are both `None`. | Matched | Pass |

## 6. Additional Automated Test Cases

| Test Case ID | Test Description | Input | Expected Output | Actual Output | Status |
|---|---|---|---|---|---|
| TC11 | Re-initialising keeps data (simulated restart) | 1 book, then `init_db()` again | Still 1 record | 1 record | Pass |
| TC12 | Persistence across connections | Insert, then read with a new `sqlite3` connection | Record visible | "Deep Learning" read back | Pass |
| TC13–TC20 | Invalid input rejected (8 cases) | The 8 inputs listed below | `ValueError` with a clear message, and nothing inserted | Every case raised the expected error, and 0 records were stored | Pass |
| TC21 | Duplicate prevention | Same title, author and category in different letter case | `DuplicateBookError`. A different author is allowed. A deliberate "separate record" is allowed. | Matched (3 records in total) | Pass |
| TC22 | Case-insensitive search, filter and sort | Search "PYTHON" and "mckinney", filter Programming, sort "Fewest copies" | 2 results, 1 result, 1 result and the order 7, 15, 18 | Matched | Pass |
| TC23 | SQL wildcards and injection treated as text | Search for "100%" and "%". Store the title `x'); DROP TABLE books; --` | Literal matching. The table is not dropped. | Correct matches, and 3 records remained | Pass |
| TC24 | Recent, top and low-stock lists | 6 books with copies 8, 3, 0, 12, 5 and 6 | Recent IDs 6, 5, 4. Top copies 12, 8, 6. Low stock 0, 3, 5. Status counts 1 out of stock, 2 low and 3 in stock. | Matched | Pass |
| TC25 | Percentages, highest and lowest category | Programming 30, Mathematics 10, Management 0 | Shares of 75%, 25% and 0%. Highest is Programming. Lowest is Mathematics, because the zero-copy category is excluded. | Matched | Pass |
| TC26 | CSV export | 1 book, then export | Header row and data row with real values. An empty export has the header only. | Matched | Pass |
| TC27 | Sample data loads only once | `seed_sample_data()` run twice | First run inserts 17 books. Second run inserts 0. All 6 categories present. | 17, then 0, and 6 categories | Pass |
| TC28 | Database status report | 1 book | Connected, table exists, 1 record, 4 copies, columns listed | Matched | Pass |
| TC29 | Unopenable database path | A path inside a folder that does not exist | Friendly `LibraryDatabaseError` instead of a crash | Error raised | Pass |

The eight invalid inputs for TC13–TC20 are:

- an empty title;
- a blank title (spaces only);
- an empty author;
- no category;
- an unknown category;
- 2.5 copies;
- "ten" copies;
- `True` as copies.

## 7. Application (Page) Test Cases — Streamlit AppTest

| Test Case ID | Test Description | Input | Expected Output | Actual Output | Status |
|---|---|---|---|---|---|
| TC30–TC34 | Each of the 5 pages runs on an empty database | Dashboard, Add Book, Book Inventory, Analytics and Database Status, each with 0 records | No exception, and the database file is created by app start-up | No exceptions on any page | Pass |
| TC35–TC39 | Each of the 5 pages runs with sample data | The same 5 pages with 17 records | No exception | No exceptions on any page | Pass |
| TC40 | Add Book form saves to the database | Title "Clean Code", author "Robert C. Martin", Programming, 7 copies, then Save | 1 record with 7 copies in SQLite. The form is cleared afterwards. | 1 record, 7 copies, empty title field | Pass |
| TC42 | Dashboard figures match SQLite | Sample data. Compare the dashboard text with direct `sqlite3` queries. | The header SUM and COUNT, the stock-health %, the top book's share and its lead over the next book all equal the SQL results | All matched | Pass |
| TC43 | Dashboard ties and zero copies | Two books, both with 0 copies | Tie listed ("Tied with Tie Two"), 0% in stock, and no division error | Matched | Pass |
| TC41 | Add Book form rejects an empty title | Author and category only, then Save | No record stored, and the message "Book title cannot be empty" is shown | 0 records, message displayed | Pass |

## 7a. Remove Book Test Cases (improvement prompt)

These tests were added for the Remove Book feature. All of them use temporary databases. They were run on Python 3.13 and Python 3.11, and all passed.

| Test Case ID | Test Description | Input | Expected Output | Actual Output | Status |
|---|---|---|---|---|---|
| TC44 | Remove deletes exactly that record | 2 books, remove the first | `True`, and only the second book remains | Matched | Pass |
| TC45 | Removal persists | Remove a book, then count it through a new `sqlite3` connection | 0 rows with that ID | 0 rows | Pass |
| TC46 | Missing ID | `remove_book(999)` with 2 books | `False`, and every row unchanged | Matched | Pass |
| TC47 | Other records and same-title twin untouched | Two "Clean Code" records (second saved as a separate edition) and one other book, remove the first | The twin and the other book remain, unchanged | Matched | Pass |
| TC48 | Totals recalculated | 10 + 20 + 15 copies, remove the 20 | SUM 25, COUNT 2 | 25 and 2 | Pass |
| TC49 | Most available book after removing the top book, with a tie | 30, 12, 12, 1 copies, remove the 30 | Top book is "Tie One", and both tied books are listed | Matched | Pass |
| TC50 | Category summary updates; a category disappears | Programming 4 + 6, Mathematics 9; remove one Programming book, then the only Mathematics book | Programming 1 record, 6 copies; Mathematics no longer listed | Matched | Pass |
| TC51 | Removing the last book | 1 book, remove it | Empty list, SUM 0, COUNT 0, no most available book, empty summary, database status still connected, and a new book can be added | Matched | Pass |
| TC52 | A book with 0 copies can be removed | 1 book with 0 copies | `True`, 0 records | Matched | Pass |
| TC53 (8 cases) | Invalid IDs rejected | `None`, `0`, `-1`, `2.5`, `"abc"`, `True`, `"1 OR 1=1"`, `"1"` | `ValueError` "Book ID must be a positive whole number", and all rows unchanged | Matched for all 8 | Pass |
| TC54 | AUTOINCREMENT IDs are not reused | Remove the highest ID, then add a book | The new ID is larger than the removed one | Matched | Pass |
| TC55 | Database error is friendly | `remove_book(1)` on a path inside a missing folder | `LibraryDatabaseError`, not a crash | Raised | Pass |
| TC56 | Remove controls need confirmation (AppTest) | Sample data, select a book, do not tick the box | Selectbox lists every record as "ID · Title · Author"; the warning is shown; the Remove button is disabled and cannot be clicked; no record removed | Matched | Pass |
| TC57 | Confirmed removal (AppTest) | Select the most available book, tick the box, click Remove | One record and its copies removed, the "Book removed" notice names the title and ID, the section resets, the sidebar shows the new count, and the old button cannot be clicked again | Matched | Pass |
| TC58 | Stale selection (AppTest) | Select and confirm a book, remove it directly in the database, then click Remove | "This book is no longer in the library" message, no exception, other book kept | Matched | Pass |
| TC59 | Removing the last book in the app (AppTest) | 1 book, remove it | Success notice and the empty state, with no remove controls | Matched | Pass |
| TC60 | Empty database (AppTest) | No books, open Book Inventory | Empty state, no remove selectbox or button, no error | Matched | Pass |
| TC61 | Dashboard after a removal (AppTest) | Sample data, remove the most available book, open the Dashboard | SUM, COUNT and the new most available book equal direct `sqlite3` queries | Matched | Pass |

## 8. Manual / Browser Test Cases

These checks were carried out on the running application with `streamlit run app.py --server.headless true` and an automated Chromium browser (Playwright) during development. Screenshots were taken and inspected at each step.

| Test Case ID | Test Description | Input / Action | Expected Output | Actual Output | Status |
|---|---|---|---|---|---|
| MT01 | App starts and creates `library.db` | Start the app in a fresh copy of the project, then open the browser | Health check OK. `library.db` created. Sidebar shows "Connected" with 0 records. | `library.db` created (12 KB). Sidebar showed Connected, 0, 0. | Pass |
| MT02 | Empty-library experience | Open Dashboard, Inventory and Analytics with 0 records | Friendly empty states with links. No errors or broken charts. | Empty states displayed on all three pages | Pass |
| MT03 | Validation message in the browser | Click Save with an empty form | Red "Please check the form: Book title cannot be empty" | Shown as expected | Pass |
| MT04 | Add a book in the browser | Clean Code / Robert C. Martin / Programming / 12 | Green success banner with Book ID 1. Form cleared. Live KPI cards update to 12 copies and 1 record. | Matched. The database row is `(1, 'Clean Code', 'Robert C. Martin', 'Programming', 12)`. | Pass |
| MT05 | Duplicate warning in the browser | "clean code" / Robert C. Martin / Programming | Amber warning naming the existing Book ID 1, and no new row | Warning shown, and still 1 row | Pass |
| MT06 | Sample data script is safe to repeat | `python seed_data.py` run twice | First run adds 17 books. Second run reports that nothing was added. | "Added 17 sample books…", then "…already contains books, so no sample data was added" | Pass |
| MT07 | Persistence after restart | Stop and restart Streamlit, then reopen | Same 17 records and 178 copies | Sidebar showed 17 records and 178 copies | Pass |
| MT08 | CSV export | Click "Full inventory (CSV)" on Book Inventory | File `librix_inventory.csv` with a header and 17 data rows from SQLite | 18 lines. The first data row is `1,Python Crash Course,Eric Matthes,Programming,18`. | Pass |
| MT09 | Deep link to a page on a fresh server | Open `/Database_Status` directly as the first request | Themed page with the sidebar | **Failed at first**: the page rendered unstyled. Fixed by renaming `pages/` to `app_pages/` (see section 9). Passed on retest. | Pass (after fix) |
| MT10 | Responsive layout | 400 px wide viewport | Columns stack, the sidebar collapses behind a menu button, and the inventory table scrolls horizontally | Matched | Pass |
| MT11 | Laptop-width layout (second design pass) | Every page at a 1280 px wide window | One-line KPI labels, unclipped charts and legends, and all six inventory columns visible without scrolling | Matched after the second-pass fixes, and re-checked in the browser | Pass |
| MT13 | Functional audit in the browser, with a restart | Add 10 + 20 + 15 copies, try the duplicate "  book   a " / "AUTHOR  A", restart Streamlit, open the Dashboard and Analytics | 3 rows in `library.db`, duplicate blocked, and after the restart 3 records and **45** copies, most available Book B, categories 3 / 6 | Matched exactly | Pass |
| MT14 | Redesigned dashboard first impression | Open the Dashboard at 1280 px and 400 px with sample data, then with an empty library | At 1280 px, the header, stock health, statistics cards, most available book and chart are visible on the first screen. The mobile layout stacks cleanly, and the empty library shows its welcome message. | Matched | Pass |
| MT15 | Remove Book in the browser (temporary copy of the database, not `library.db`) | Sample data (17 books, 178 copies). Select "10 · Higher Engineering Mathematics · B. S. Grewal", check the button state, tick the confirmation, then double-click Remove. Then visit every page and download the CSV. | Button disabled until confirmed. One record removed, even with a double click. Success notice and toast. Sidebar, Dashboard, Analytics and Database Status show the new figures. CSV no longer contains the book. | Button disabled, then enabled. 16 records and 153 copies (178 − 25) everywhere; the dashboard's most available book became Hands-On Machine Learning (22). CSV had 16 data rows without the removed book. No exceptions on any page. | Pass |
| MT12 | Flows re-tested after the second design pass | Empty states, empty-title error, successful add, duplicate warning | Same behaviour as MT02–MT05, plus a toast on a successful save | Matched. The database contained exactly 1 row afterwards. | Pass |

## 9. Defects Found and Fixed During Testing

| # | Defect | Cause | Fix |
|---|--------|-------|-----|
| 1 | Opening a page URL directly on a freshly started server showed the page without the theme or sidebar | A folder named `pages/` makes Streamlit use its older automatic multipage mode alongside `st.navigation` | Renamed the folder to `app_pages/`, then re-tested MT09 |
| 2 | Page smoke tests could not find `app.py` | `AppTest.from_file` resolves paths relative to the test file | Used an absolute path built from `__file__` |
| 3 | The default Streamlit data table cut off the Stock Status column and hid copy numbers | Too many wide columns | Replaced it with a custom, scrollable HTML table with category badges and status pills |
| 4 | The donut chart's outside percentage labels were clipped | Chart margins were too small | Increased the margins and set the legend to two columns |
| 5 | Raw SQL could store 2.5 or text in `available_copies` (AUD-07b) | SQLite's INTEGER type does not enforce type on its own | Added a `CHECK (typeof(available_copies) = 'integer' AND available_copies >= 0)` constraint |
| 6 | A database-rule rejection surfaced as a raw `IntegrityError` (AUD-07d) | Not converted in `add_book()` | Converted to a clear `ValueError` that is shown on the form |
| 7 | "Clean   Code" was not recognised as a duplicate of "Clean Code" (AUD-09, AUD-09b) | Inner spaces were not normalised | Titles and authors now have repeated spaces collapsed before saving and comparing |
| 8 | Accented letter-case variants were not matched (AUD-09c) | SQLite `lower()` and `NOCASE` are ASCII-only | Registered a Unicode `casefold()` SQL function for duplicate checks and search |
| 9 | The duplicate check and the insert used separate connections, and there was no save-once guard (AUD-09d) | Two-step check-then-insert | Both now run in one `BEGIN IMMEDIATE` transaction, and each form can be saved only once |
| 10 | A database error mid-page caused a traceback (AUD-11) | Errors were only handled at start-up | `app.py` now catches database errors while any page runs and shows a notice |

## 10. Conclusion

All 100 automated tests pass on Python 3.11 and Python 3.13 (75 original tests, unchanged, plus 25 Remove Book tests). The functional audit's first run found 9 real weaknesses (defects 5–10 above), and all of them were fixed and re-tested. All 15 manual browser checks passed (one of them after the fix in defect 1). Together they cover:

- the five mandatory features;
- the empty database, invalid input, negative and zero copies, and duplicates;
- persistence and CSV export;
- removing books, including confirmation, stale selections, invalid IDs and recalculated statistics.
