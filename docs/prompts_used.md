# LIBRIX — Prompt Engineering Documentation

This document records the prompts that were **actually used** to develop LIBRIX with an AI coding assistant (Claude). It distinguishes between:

- **the original master prompt**, a single, detailed specification that drove most of the work, and
- **subsequent improvement prompts**, short follow-up prompts sent later.

> **Honesty note:** the eight headings below are the structure required by the course. Development did **not** use eight separate prompts. Only **four different** prompts were written by the student during the session documented here:
>
> 1. The master prompt (Prompt 1).
> 2. The UI/UX design audit prompt (Prompt 5). This prompt was sent **twice**, with identical text. The second time, it was sent after the first finished version had been reviewed, and it led to a second, deeper refinement pass.
> 3. The functional audit prompt (Prompt 6).
> 4. The dashboard first-impression prompt (Prompt 5b, a second UI/UX prompt).
>
> For the other headings, this document states which part of the master prompt covered that phase and what was produced. It does not invent a prompt that was never sent. If you send further prompts later (for example, while preparing screenshots or the viva), add them to section 10 with their exact text.

---

## Prompt 1: Requirement Analysis (Original Master Prompt)

| | |
|---|---|
| **Type** | Original master prompt |
| **Used** | Yes. This was the first prompt. |
| **Full text** | [docs/master_prompt.md](master_prompt.md) (verbatim) |

**Summary of the prompt:**

- It asks the AI to act as a complete senior development team: architect, Python developer, Streamlit specialist, SQLite engineer, UI/UX designer, QA engineer and documentation specialist.
- It asks for LIBRIX, a Streamlit + SQLite library management system.
- It fixes the technology stack, the `books` schema, the five mandatory features, six additional features, a premium dark UI, the testing and documentation requirements, and a seven-phase workflow.
- It ends with "Begin with PHASE 1: REQUIREMENT ANALYSIS."

**Prompt-engineering techniques used in it:**

- **Role prompting:** a multi-role senior team.
- **Explicit constraints:** "Do not replace Streamlit…", "Do not change the required schema".
- **Worked example to remove ambiguity:** 10 + 20 + 15 = 45 copies, to separate SUM from COUNT.
- **Positive and negative design guidance:** a "Design direction" list and an "Avoid" list.
- **Phased workflow:** analysis, then design, then build, refine, test, document and audit.
- **Honesty guard-rails:** "Do not claim tests passed unless you actually execute them", "Do not create fake screenshots".
- **Definition of Done checklist.**

**What it produced in Phase 1:**

- A requirement breakdown, posted before any code was written:
  - the mandatory features;
  - the enhancements;
  - the database, UI, testing and documentation requirements.
- A list of design decisions for the ambiguous points:
  - what counts as a duplicate;
  - the low-stock threshold;
  - how ties are handled;
  - that sample data loads only into an empty database.

---

## Prompt 2: Database Design

| | |
|---|---|
| **Type** | Section of the master prompt (sent in the same message as Prompt 1, not as a separate message) |
| **Covered by** | Master prompt, Part 3 (Database Architecture) and Phase 2 |

**Exact prompt text (Phase 2 of the master prompt):**

```text
PHASE 2: DATABASE DESIGN

Design the SQLite database.

Explain the schema, constraints and SQL queries required for the five mandatory features.
```

**Exact prompt text (Part 3 of the master prompt):**

```text
# PART 3 — DATABASE ARCHITECTURE

Create a SQLite database:

library.db

Create the following table:

Table name: books

Required columns:

1. book_id
   - INTEGER
   - PRIMARY KEY
   - AUTOINCREMENT

2. book_title
   - TEXT
   - NOT NULL

3. author_name
   - TEXT
   - NOT NULL

4. category
   - TEXT
   - NOT NULL

5. available_copies
   - INTEGER
   - NOT NULL
   - Must be greater than or equal to zero.

Use appropriate database constraints wherever possible.

The database must be initialized automatically when the application starts.

Use a separate database utility module for:

- Establishing SQLite connections.
- Creating the database and table.
- Inserting records.
- Retrieving records.
- Calculating statistics.
- Retrieving category summaries.

Use parameterized SQL queries throughout the application to prevent SQL injection.

Use context managers or proper connection handling to ensure database connections are closed correctly.

Do not create additional mandatory database tables or change the required schema.

The database must preserve records even after the application is closed and restarted.

---
```

**What was produced:**

- The `books` table with `CHECK` constraints:
  - non-blank title and author;
  - the category must be one of the six allowed values;
  - `available_copies` must be a whole number (`typeof(...) = 'integer'`, added during the functional audit) and `>= 0`.
- The SQL for each mandatory feature:
  - a parameterized `INSERT`;
  - `SELECT … WHERE casefold(book_title) LIKE ? ESCAPE '\'` (case-insensitive search; it began as `COLLATE NOCASE` and was changed during the functional audit, Prompt 6);
  - `SUM(available_copies)` and `COUNT(*)`;
  - `ORDER BY available_copies DESC LIMIT 1`;
  - `GROUP BY category`.

This design was posted together with the Phase 1 analysis.

---

## Prompt 3: Application Architecture

| | |
|---|---|
| **Type** | Section of the master prompt (sent in the same message as Prompt 1, not as a separate message) |
| **Covered by** | Master prompt, Part 7 (Application Architecture). The exact text is in [master_prompt.md](master_prompt.md), Part 7. |

**What was produced:** the modular structure described in the README (`database.py`, `utils/helpers.py`, `utils/ui.py`, `utils/charts.py` and five page files).

One deviation from the suggested structure was justified during testing. The pages folder was renamed from `pages/` to `app_pages/` because `pages/` conflicts with the custom `st.navigation` sidebar. See the testing report, defect 1.

---

## Prompt 4: Core Application Development

| | |
|---|---|
| **Type** | Section of the master prompt (sent in the same message as Prompt 1, not as a separate message) |
| **Covered by** | Master prompt, Parts 4, 5, 8 and 10, and Phase 3. The full feature text is in [master_prompt.md](master_prompt.md), Part 4. |

**Exact prompt text (Phase 3 of the master prompt):**

```text
PHASE 3: APPLICATION DEVELOPMENT

Create the complete project structure.

Implement:
- Database initialization.
- Database operations.
- Streamlit navigation.
- Dashboard.
- Add Book.
- Book Inventory.
- Total Books.
- Most Available Book.
- Category Summary.
- Analytics.
- Database Status.
```

**What was produced:**

- All five pages.
- Validation and duplicate protection.
- CSV export.
- Stock-status labels.
- Sample data that loads only into an empty database.
- Database error handling.

---

## Prompt 5: UI/UX Enhancement (Improvement Prompt)

| | |
|---|---|
| **Type** | Subsequent improvement prompt, written by the student |
| **Used** | Yes, twice with the same text. The first time was while the application was being built. The second time was after the first finished version had been delivered. |

**Exact text of the prompt:**

```
Act as a world-class SaaS product designer and senior frontend experience specialist.

Audit the entire LIBRIX application from a visual design perspective.

I want the interface to look like a premium commercial software product, not a typical Streamlit college assignment.

Inspect every page individually:

1. Dashboard
2. Add Book
3. Book Inventory
4. Analytics
5. Database Status

Improve the visual experience with:

- A consistent premium dark navy and purple design system.
- Better typography and spacing.
- Sophisticated KPI cards.
- Elegant sidebar navigation.
- Professional tables.
- Visually appealing charts.
- Consistent iconography.
- Subtle hover effects.
- Better empty states.
- Clear success and error notifications.
- Responsive layouts.

Pay special attention to visual hierarchy and consistency.

Do not make the application excessively flashy. It should look elegant, modern and professional.

IMPORTANT:
Do not modify the database schema.
Do not remove or break any mandatory functionality.
Do not replace SQLite.
Do not introduce unnecessary dependencies.

Inspect the actual files, implement the improvements and run the application to verify that the changes work.

Do not just describe design suggestions. Implement them.
```

**Prompt-engineering techniques:**

- Role prompting (product designer).
- A page-by-page checklist.
- A list of quality attributes.
- Explicit "do not break" constraints.
- A demand for implementation and verification rather than suggestions.

**What the first use produced:** each page was run and screenshotted in a real browser, and the visible problems were fixed. These are recorded in the project report, section 13.8.

- **Typography and spacing:**
  - Page titles were too far from their subtitles, and the hero header was too tall.
  - The sidebar links were too widely spaced.
  - The select boxes used a larger font than the text inputs.
- **KPI cards:** analytics cards with long values had uneven heights.
- **Tables:**
  - The default data table cut off the Stock Status column.
  - It was replaced with a custom table with category colour dots, copy bars and status pills.
- **Charts:**
  - The bar chart's category labels were rotated.
  - The donut chart's outside labels were clipped.
- **Small screens:**
  - The sidebar now collapses by default.
  - Badges in compact lists are hidden.
  - The table scrolls horizontally.
- **Colours:** the category colour palette was checked for colour-vision-deficiency separation against the dark surface.

**What the second use produced:** every page was re-inspected at a 1280 px laptop width, where 10 further problems were visible. All of them were fixed and re-verified in the browser at desktop and mobile widths:

- **KPI cards:**
  - Long labels wrapped onto two lines, so the labels were shortened and are now kept to one line.
  - Each card gained a thin accent line in its colour.
  - Ratio cards gained a progress meter (categories represented, books needing attention, matching records, and the highest and lowest category share).
- **Donut charts:** the outside labels were clipped and the legend was cut off. The donut now has a centre total and an HTML legend listing each category's copies and share, in the same order as the slices.
- **Category bar chart:** the labels overlapped, so it now uses horizontal bars.
- **Inventory table:**
  - The Stock Status column scrolled out of view, so the table now uses fixed column widths that fit a laptop screen.
  - Categories are shown as colour dots instead of pills, for consistency with the other tables.
- **Book lists:**
  - The category pill squeezed titles, so the category now appears as a coloured dot in the sub-line.
  - The low-stock list keeps its status pill.
- **Sort options:** the long labels were truncated, so they were renamed to "Most copies" and "Fewest copies".
- **Add Book:**
  - The checkbox label was shortened, with the explanation moved into a tooltip.
  - A "Before you save" card lists the validation rules.
  - A toast notification appears alongside the success banner.
- **Database Status:**
  - The eight status tiles now form an even 4 × 2 grid (2 columns on small screens).
  - The text in the bordered panels now matches the rest of the app.
- **Navigation and links:**
  - The active sidebar item has a violet accent bar.
  - In-page links (for example, on empty states) are styled as buttons.
  - Inputs show a violet focus ring.

---

## Prompt 5b: UI/UX Enhancement, Dashboard First Impression (Improvement Prompt)

| | |
|---|---|
| **Type** | Subsequent improvement prompt, written by the student |
| **Used** | Yes. It was sent after the functional audit. |

**Exact text of the prompt:**

```
Act as a product designer preparing a software application for a high-stakes academic demonstration.

I want the LIBRIX dashboard to create an excellent first impression within the first five seconds of opening the application.

Improve the dashboard specifically.

Prioritize:

1. A visually striking but professional header.
2. A clear inventory overview.
3. Attractive statistics cards.
4. A prominent most-stocked-book section.
5. A beautiful category distribution chart.
6. A top-five inventory section.
7. A recent additions section.
8. A low-stock overview.

Use real SQLite data.

Create a strong visual hierarchy so that the most important information is immediately visible.

Ensure that charts and statistics are understandable even to someone seeing the application for the first time.

Do not introduce fake statistics or decorative elements that do not communicate useful information.

Keep the application lightweight and reliable.

Implement the improvements directly in the project and verify them.
```

**Prompt-engineering techniques:**

- Role prompting (a product designer for a demonstration).
- A clear goal: a strong first impression within five seconds.
- A prioritised, numbered list of sections.
- A constraint against fake statistics and purely decorative elements.
- A requirement to implement and verify.

**What it produced (dashboard only):**

- **Header:** a plain-language sentence summarising the live inventory, for example "The library holds 178 available copies of 17 titles across 6 of 6 categories. 5 titles need restocking." Beside it is a **stock health** panel showing the percentage of titles in stock, with a stacked bar and counts for In, Low and Out of Stock. The header also shows the time the figures were calculated.
- **Statistics cards:**
  - The *Total copies* card is visually highlighted as the most important figure.
  - The labels are written in plain words.
  - The *Categories covered* and *Need restocking* cards have progress meters.
- **Most available book:** shows the book's share of all copies (with a bar) and its lead over the next book. Tied books are listed.
- **Category distribution:**
  - A one-sentence takeaway above the chart, for example "Artificial Intelligence holds the most copies: 24% of the library".
  - The donut has a centre total.
  - The legend has headed columns (Titles, Copies, Share).
- **Top five:** each book has a bar comparing it with the highest stock.
- **Recent additions and low stock:**
  - Clearer subtitles.
  - The five lowest-stock books are shown, with a link to the full inventory.
- **Information order:** the header, statistics, spotlight and chart are all visible in the first screen on a 1280 px laptop.

No statistic is invented. Every number is calculated from `library.db`. Two new automated tests compare the dashboard's header figures with direct SQLite queries, and check the tie case and the zero-copy case.

---

## Prompt 6: Testing and Debugging (Functional Audit Prompt)

| | |
|---|---|
| **Type** | Subsequent improvement prompt, written by the student |
| **Used** | Yes. It was sent after the second design pass. |

Before this prompt, testing was driven by Part 9 of the master prompt, which produced 44 tests. This prompt asked for a stricter, independent audit.

**Exact text of the prompt:**

```
Act as a strict senior database engineer and software quality auditor.

Perform a complete functional audit of LIBRIX against the original college problem statement.

Verify each mandatory requirement:

1. Add Book.
2. View Books.
3. Total Books.
4. Most Available Book.
5. Category Summary.

Pay particular attention to:

- Whether records are actually saved in library.db.
- Whether records remain after restarting the application.
- Whether total books means SUM(available_copies).
- Whether unique book records are calculated separately.
- Whether the most available book is identified correctly.
- Whether category summaries use SQL GROUP BY.
- Whether empty database conditions work.
- Whether negative copies are rejected.
- Whether parameterized queries are used.
- Whether duplicate submissions are handled.
- Whether all dashboard figures come from SQLite.

Create test cases and execute them.

Inspect the actual implementation instead of assuming it works.

Fix every issue you discover.

At the end, provide a clear audit report showing each requirement, its verification and its result.

Do not mark anything as passed without actually testing it.
```

**Prompt-engineering techniques:**

- Role prompting (a *strict* auditor).
- An explicit checklist of audit points.
- "Inspect the actual implementation instead of assuming."
- A fix-everything instruction.
- A required output format (an audit report).
- An honesty constraint.

**What it produced:**

- `tests/test_audit.py`, with 29 audit test cases. On the first run, 19 passed and 10 failed.
- Six fixes:
  - a whole-number `CHECK` constraint;
  - a friendly error for database-rule rejections;
  - normalisation of repeated spaces;
  - Unicode case-insensitive matching;
  - an atomic duplicate check with a save-once form guard;
  - handling of database errors while a page is open.
- A browser test with a real Streamlit restart.
- [audit_report.md](audit_report.md).

The full suite is now 73 of 73 passing.

---

## Prompt 7: Documentation Generation

| | |
|---|---|
| **Type** | Section of the master prompt (sent in the same message as Prompt 1, not as a separate message) |
| **Covered by** | Master prompt, Part 11 (Documentation) and Phase 6. The exact text is in [master_prompt.md](master_prompt.md), Part 11. |

**What was produced:**

- `README.md`;
- `docs/project_report.md`;
- this file;
- `docs/testing_report.md`;
- `docs/master_prompt.md`.

---

## Prompt 8: Final Quality Assurance (Rubric Evaluation Prompt)

| | |
|---|---|
| **Type** | Separate improvement prompt (sent after Prompt 6 and Prompt 5b) |
| **Also covered by** | Master prompt, Part 15 (Final Definition of Done) and Phase 7, which produced the requirement checklist in the project report, section 16.2 |

**Exact prompt text:**

```text
Now act as a strict college evaluator assessing LIBRIX out of 100 marks.

Use this exact evaluation rubric:

PROMPT ENGINEERING — 25 MARKS
- Requirements Prompt: 5
- Database Design Prompt: 5
- Code Generation Prompt: 10
- Improvement Prompts: 5

DATABASE DESIGN — 15 MARKS
- Database Creation: 5
- Table Design: 5
- Data Storage and Retrieval: 5

WORKING APPLICATION — 30 MARKS
- Add Book: 10
- View Books: 5
- Total Books: 5
- Most Available Book: 5
- Category Summary: 5

DOCUMENTATION — 20 MARKS
- Project Report: 10
- README: 10

SCREENSHOT EVIDENCE — 10 MARKS
- All required screenshots submitted: 10

Evaluate the actual implementation.

For every category:
- Identify what is implemented.
- Identify what is missing.
- Identify possible reasons for losing marks.
- Recommend specific improvements.
- Give an honest score.

Do not award full marks simply because a feature exists in the code. Verify whether it works.

Finally, prioritize the remaining improvements according to how much they could improve our evaluation score.

Do not unnecessarily rewrite working code. Fix only genuine issues.
```

**What the AI did:**

- Unzipped the delivered `LIBRIX.zip` into a new folder, created a fresh virtual environment, installed `requirements.txt` and ran the tests: 75 passed.
- Started the unzipped app, added three books through the browser, confirmed the duplicate warning, restarted the server and confirmed the records, the total (45), the most available book and the category summary were still correct.
- Scored the project against the rubric and listed the remaining improvements by how many marks they could recover.

**What changed (only genuine issues, no working code was rewritten):**

- The project report and this file still described the title and author search as `LIKE … COLLATE NOCASE`. The code had used a Unicode `casefold()` function since the functional audit, so the documented SQL was corrected.
- Prompts 2, 3, 4 and 7 were labelled "No separate prompt". They now say plainly that they were sections of the master prompt sent in the same message, and quote the exact text of those sections.

**Result of the evaluation:** recorded in the conversation. The main marks still open are the screenshots and the student details on the report's title page, which only the student can provide.

---

## Prompt 9: Remove Book Feature (Improvement Prompt)

| | |
|---|---|
| **Type** | Separate improvement prompt (sent after Prompt 8) |
| **Goal** | Add a safe Remove Book feature without changing the schema or any existing behaviour |

**Exact prompt text:**

```text
IMPROVEMENT PROMPT: Add a "Remove Book" feature to LIBRIX

CONTEXT
LIBRIX is our Streamlit + SQLite Library Management System. The code is in app.py, database.py, app_pages/, utils/ and tests/. Read the existing code and tests first and follow their patterns. Do not rewrite anything that already works.

TASK
Add a Remove Book feature so a librarian can delete a book record that was entered by mistake or is no longer held.

HARD CONSTRAINTS
- Do not change the books table schema, column names, types or constraints.
- Use parameterized SQL only: DELETE FROM books WHERE book_id = ?. Never build SQL from user input.
- All data logic goes in database.py, and only database.py runs SQL. Pages call it and contain no SQL.
- Use the existing connection context manager. Keep the existing theme and UI components in utils/ui.py.
- Do not add new dependencies or change requirements.txt.

DATABASE LAYER (database.py)
Add remove_book(book_id), following the style of the existing functions:
- Validate that book_id is a positive whole number (reject None, text, floats, booleans, 0 and negatives) with a clear error, consistent with how add_book reports validation errors.
- Run the delete atomically and return whether a row was actually deleted (True/False). A missing ID returns False and changes nothing.
- Handle database errors with the same friendly-error approach used elsewhere.

USER INTERFACE (Book Inventory page)
- Add a "Remove a book" section where the librarian picks a book from a selectbox labelled "ID · Title · Author" (read from SQLite).
- Show the selected book's details and a warning that removal is permanent.
- Require explicit confirmation (a checkbox) before the Remove button is enabled.
- On success, show the existing success-notice style with the removed title and ID, then refresh so the table and the sidebar totals update immediately.
- If the book was already removed (stale selection), show a clear message instead of crashing.
- Empty database: show the existing empty state with no remove controls and no error.
- Prevent a double click from deleting twice or raising errors.

PYTEST TEST CASES (required)
Add tests to tests/test_database.py and tests/test_app_pages.py, in the existing style, using temporary databases. At minimum:
1. Removing an existing book deletes exactly that record and returns True.
2. The deletion persists across a new connection.
3. Removing a non-existent ID returns False and leaves all rows unchanged.
4. Other records are untouched, and removing one of two same-title records keeps the other.
5. Total copies (SUM) and unique records (COUNT) are recalculated correctly after removal.
6. The most available book updates after the current top book is removed; ties are handled.
7. The category summary updates, and a category disappears when its only book is removed.
8. Removing the last remaining book leaves a valid empty database, and every statistic and page still works.
9. A book with 0 copies can be removed.
10. Invalid IDs are rejected: None, 0, -1, 2.5, "abc", True and an injection-style string such as "1 OR 1=1". After each, the table still has all its rows.
11. AUTOINCREMENT IDs are not reused: after deleting the highest ID, a new book gets a larger ID.
12. UI test (Streamlit AppTest): the remove controls render with sample data, the button does nothing without confirmation, confirming and clicking removes the record and shows the success notice, and the empty database shows the empty state without errors.
13. A dashboard test that the figures match direct SQLite queries after a removal.
Use parametrization where sensible and clear test names.

REGRESSION SAFETY (mandatory)
- All 75 existing tests must still pass, unmodified. Do not edit, delete, skip or loosen any existing test or assertion. Only add new tests.
- If any existing test fails, the new code is wrong. Fix the new code, not the test.
- Do not change the behaviour of add_book, search, totals, most-available, category summary, CSV export, sample data or duplicate detection.
- Keep the existing audit rules satisfied: SQL text contains only constants, pages read figures from the database and never from hard-coded values, and each form can be saved only once.
- Do not run, test or demo against the real library.db. Use temporary databases or a copy, and never leave library.db modified.

WORKFLOW
1. Run python -m pytest -v first and report the baseline result (it should be 75 passed).
2. Briefly state your plan.
3. Implement.
4. Run python -m pytest -v again and fix every failure. Do not claim tests passed unless you ran them. Report the exact result line and the new total.
5. Run the app against a temporary copy of the database and manually check the remove flow, plus Dashboard, Add Book, Inventory, Analytics, Database Status and CSV export.
6. Update docs: README.md (features, test counts and the list of tests), docs/testing_report.md (the new test cases with real results), and remove "delete operations" from the future scope.
7. Add this exact prompt, verbatim, to docs/prompts_used.md as the next improvement prompt, without altering any earlier entries.
8. Finish with a short summary of the files changed and the test results.
```

**What the AI did:**

- Ran the baseline: `75 passed`.
- Added `validate_book_id()` and `remove_book()` to `database.py`. The delete is `DELETE FROM books WHERE book_id = ?` inside a `BEGIN IMMEDIATE` transaction, through the existing `get_connection()` context manager.
- Added a "Remove a book" section to `app_pages/3_Book_Inventory.py`: an "ID · Title · Author" selectbox, the book's details, a permanent-removal warning, a confirmation checkbox, and a Remove button that stays disabled until the box is ticked. The removal runs in a button callback that is bound to the book shown on screen, so a stale selection shows a clear message, and each remove section can delete only once, so a double click cannot remove two books.
- Added a trash icon to `utils/ui.py`. No other UI component was changed.
- Added 25 tests (TC44–TC61): 19 in `tests/test_database.py` and 6 in `tests/test_app_pages.py`. No existing test was changed.
- Final result: `100 passed` on Python 3.13 and Python 3.11.
- Checked the flow in a real browser against a temporary copy of the database (MT15 in the testing report). The real `library.db` was never opened.

**Changes made after testing:** the first browser check showed that the success notice appeared at the top of the page while the librarian was looking at the remove section at the bottom. The notice was moved into the remove section, and kept at the top only when the last book has been removed.

---

## 9. Prompt Timeline

| Order | Prompt | Type |
|-------|--------|------|
| 1 | Master Development Prompt: LIBRIX | Original master prompt |
| 2 | UI/UX visual design audit | Improvement prompt |
| 3 | UI/UX visual design audit (same text, sent again) | Improvement prompt, repeated for a second refinement pass |
| 4 | Strict functional audit (database engineer / QA auditor) | Improvement prompt |
| 5 | Dashboard first impression (product designer) | Improvement prompt |
| 6 | Strict college evaluator, 100-mark rubric | Improvement prompt (final quality assurance) |
| 7 | Add a Remove Book feature | Improvement prompt (new feature) |

## 10. Additional Prompts (add any you use later)

If you send more prompts, for example to change a feature, fix something you notice while recording the demo video, or prepare viva answers, record each one here with its exact text, the date and what changed.

| # | Date | Exact prompt text | Purpose | Result |
|---|------|-------------------|---------|--------|
| | | | | |

## 11. Reflections on Prompt Engineering

- **One detailed master prompt worked better than many vague ones.** Because the schema, the features, the edge cases (ties, zero inventory, duplicates) and the "do not" rules were stated up front, the AI asked no clarifying questions and made only small, documented decisions.
- **Worked examples remove ambiguity.** The "10 + 20 + 15 = 45" example made it impossible to confuse total copies (SUM) with the number of records (COUNT).
- **Honesty constraints matter.** The requirements to actually run the tests and not fake screenshots or prompts are why the testing report contains real results, including a defect that failed before it was fixed.
- **A focused follow-up prompt is good for quality passes.** The design audit prompt targeted one concern (visual quality) and asked for verification. That produced concrete fixes found by inspecting real screenshots, rather than generic advice.
- **An adversarial "strict auditor" prompt finds real bugs.** Asking for an audit that inspects the code rather than trusting earlier results led to tests that compare the app against raw database reads and try to break the database rules. Ten of those tests failed at first, which exposed six genuine weaknesses that the earlier tests had missed.
- **Repeating a review prompt can still find new issues.** The second identical audit prompt led to a check at a different screen width (1280 px instead of 1440 px), which revealed problems the first pass did not see.
