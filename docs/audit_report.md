# LIBRIX — Functional Audit Report

**Requested by:** the "strict senior database engineer and software quality auditor" prompt (see `docs/prompts_used.md`, Prompt 6).

**Method:**

- The implementation (`database.py`, `app.py` and every page) was read line by line.
- 29 new test cases were written in `tests/test_audit.py` and executed.
- Every failure was fixed, and the full suite was run again.
- The running app was then checked in a real browser, including a server restart.

**Environment:** a Linux container with Python 3.11.18 and 3.13.18, Streamlit 1.68.0, and SQLite 3.53.1 under Python 3.13. All tests use temporary database files.

---

## 1. Audit Summary

| # | Requirement / audit point | How it was verified | First run | Final result |
|---|---------------------------|---------------------|-----------|--------------|
| 1 | **Add Book** saves to `library.db` | AUD-01 reads the row back with plain `sqlite3`. The browser test added 3 books and the file contained exactly those rows. | Pass | **Pass** |
| 2 | **Records remain after restart** | AUD-02 writes in one Python process and reads in a new one. AUD-02b opens a new app session. In the browser, Streamlit was stopped and restarted and still showed 3 records and 45 copies. | Pass | **Pass** |
| 3 | **Total Books = SUM(available_copies)** | AUD-03 compares the app's figure with a sum of the raw rows, on 60 random books. In the browser, copies of 10 + 20 + 15 showed **45**. | Pass | **Pass** |
| 4 | **Unique records counted separately (COUNT)** | AUD-03 checks COUNT against the number of raw rows, and that it differs from the SUM. Dashboard KPI "Book records" showed 3. | Pass | **Pass** |
| 5 | **Most Available Book** is correct | AUD-04 brute-forces the maximum over the raw rows, including ties. AUD-04b confirms the query uses `ORDER BY … DESC LIMIT 1`. In the browser, the dashboard showed Book B with 20 copies. | Pass | **Pass** |
| 6 | **Category Summary uses SQL GROUP BY** | AUD-05 traces the SQL that SQLite actually executes and finds `GROUP BY category`. The results equal a manual grouping. In the browser, Analytics showed Mathematics 20, Management 15, Programming 10 and a total of 45. | Pass | **Pass** |
| 7 | **Empty database works** | AUD-06 opens Dashboard, Inventory and Analytics on an empty database and checks the empty-state messages. TC08 covers every statistic function. | Pass | **Pass** |
| 8 | **Negative copies rejected** | AUD-07 tests the Python validation (-1, -100, "-5"). AUD-07c checks that the form field's minimum is 0. AUD-07b tries raw SQL inserts. AUD-07d bypasses validation entirely. | **Fail** (3 cases) | **Pass** after fixes F1 and F2 |
| 9 | **Parameterized queries** | AUD-08 parses `database.py` and confirms that SQL text only ever contains code constants, never values. AUD-08b stores and searches `Robert'); DROP TABLE books; --` and tries `' OR '1'='1`. | Pass | **Pass** |
| 10 | **Duplicate submissions handled** | AUD-09 submits the same book twice through the form. AUD-09b uses spacing variants. AUD-09c uses Unicode letter-case variants. AUD-09d checks the save-once guard. In the browser, `"  book   a "` / `"AUTHOR  A"` was blocked. | **Fail** (4 cases) | **Pass** after fixes F3, F4 and F5 |
| 11 | **All dashboard figures come from SQLite** | AUD-10 changes the database file with plain `sqlite3`, outside the app, and the dashboard updates on the next run: SUM 30 → 100, COUNT 2 → 3, the new top book and "3 / 6" categories. AUD-10b checks that no KPI value is a literal number. | Pass (AUD-10b was too strict, see N1) | **Pass** |
| 12 | Database failure while a page is open | AUD-11 makes a query raise "database is locked" mid-page. | **Fail** | **Pass** after fix F6 |

**Totals:** 29 audit test cases. On the first run, 19 passed and 10 failed. After the fixes, **29 of 29 pass**. At the time of the audit, the full suite was **73 of 73** (32 + 12 + 29), passing on both Python 3.11 and 3.13. Two dashboard tests added later bring it to 75 of 75.

---

## 2. Issues Found and Fixed

| ID | Issue found | Evidence (first run) | Fix | Where |
|----|-------------|----------------------|-----|-------|
| F1 | The database accepted **non-whole numbers and text** in `available_copies` through raw SQL. SQLite's INTEGER column type does not enforce this on its own: 2.5, "abc" and "5 copies" were stored. | AUD-07b [2.5], [abc] and [5 copies]: `DID NOT RAISE IntegrityError` | Added `CHECK (typeof(available_copies) = 'integer' AND available_copies >= 0)`. The column names and types are unchanged. | `database.py` → `CREATE_TABLE_SQL` |
| F2 | If a database rule rejected an insert, the raw `sqlite3.IntegrityError` reached the page, which would show a crash instead of a message. | AUD-07d: `sqlite3.IntegrityError: CHECK constraint failed` | `add_book()` now turns it into a clear `ValueError` ("rejected by a database rule"), which the Add Book page shows as an error notice. | `database.add_book()` |
| F3 | Duplicates with **extra inner spaces** were not detected. "Clean   Code" was saved as a second copy of "Clean Code". | AUD-09 (2 rows instead of 1) and AUD-09b | Titles and authors are normalised before saving and comparing. The ends are trimmed and repeated spaces are collapsed. | `database.validate_book()`, `find_duplicate()` |
| F4 | Case-insensitive matching only worked for English letters. SQLite's `lower()` and `NOCASE` are ASCII-only, so "ÇALCULUS" did not match "Çalculus" in duplicate checks or search. | AUD-09c | A `casefold()` SQL function, using Python's Unicode case folding, is registered on every connection and used for duplicate checks and title and author search. | `database.get_connection()`, `search_books()` |
| F5 | The duplicate check and the `INSERT` used **two separate connections**. Two submissions arriving at the same moment could both pass the check. There was also no explicit guard against saving the same form twice. | AUD-09d, plus code inspection | The check and insert now run in **one `BEGIN IMMEDIATE` transaction**. Each Add Book form instance is recorded in `saved_form_ids` and can be saved only once. | `database.add_book()`, `app_pages/2_Add_Book.py` |
| F6 | A database error **after** start-up (for example, the file locked by another program) crashed the page with a traceback. | AUD-11: an exception was shown on the page | `app.py` wraps the page run and shows a clear error notice. | `app.py` |

**Note N1 (test correction, not a code defect):** AUD-10b first flagged `"—"` in the Analytics page as a "hard-coded KPI value". That dash is only a placeholder shown when there is no data. The test was corrected to allow that placeholder and still reject any literal number.

---

## 3. Code Inspection Notes (no change needed)

- **Feature 3:** `get_total_copies()` runs `SELECT COALESCE(SUM(available_copies), 0)`, and `get_total_records()` runs `SELECT COUNT(*)`. They are labelled separately everywhere: "Available copies" (SUM) and "Book records" (COUNT).
- **Feature 4:** `get_most_available_book()` uses `ORDER BY available_copies DESC, book_id ASC LIMIT 1`, and `get_most_available_books()` returns every tied book.
- **Feature 5:** `get_category_summary()` uses `GROUP BY category` with `COUNT(*)` and `SUM(available_copies)`.
- **Dashboard:** the figures, hero chips, sidebar, charts and lists all call `database.py` functions on every run. There is no `st.cache_data` and nothing is kept in session state. Session state holds only the form counter, the saved-form set and a one-time success message.
- **Connections:** every connection is opened in the `get_connection()` context manager and is always closed.
- **SQL text:** the only values placed into SQL text are code constants: the table name, the column list, the category list, `?` placeholders and a fixed sort order chosen from `SORT_OPTIONS`.

---

## 4. Browser Verification (real Streamlit server)

The checks were run in a fresh copy of the project, with no `library.db` at the start and a Python 3.11 virtual environment.

1. Added Book A (Programming, 10), Book B (Mathematics, 20) and Book C (Management, 15) through the Add Book form.
2. Tried to add `"  book   a "` / `"AUTHOR  A"` / Programming / 3. The duplicate warning was shown.
3. Read the file directly: `[(1, 'Book A', 'Author A', 'Programming', 10), (2, 'Book B', 'Author B', 'Mathematics', 20), (3, 'Book C', 'Author C', 'Management', 15)]`.
4. **Stopped and restarted Streamlit.** The sidebar showed *Book records 3, Available copies 45*. The dashboard contained 45, Book B (the most available) and "3 / 6".
5. The Analytics category summary showed Mathematics 1 record / 20 copies (44.4%), Management 1 / 15 (33.3%), Programming 1 / 10 (22.2%) and a total of 3 / 45.

---

## 5. Note for Users of an Earlier Copy

The stricter whole-number rule (F1) is part of the `CREATE TABLE` statement. If `library.db` was created by an earlier copy of LIBRIX, delete it once so that the table is re-created:

```powershell
Remove-Item .\library.db
```

Then reload the sample data, if needed, with `python seed_data.py`.
