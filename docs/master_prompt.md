# Master Prompt (verbatim)

This is the original master prompt that started LIBRIX development, reproduced exactly as it was submitted. The only change is formatting: the suggested folder tree in Part 7 is placed in a code block so that Markdown displays it correctly. It is referenced from [prompts_used.md](prompts_used.md) as **Prompt 1**.

---

# MASTER DEVELOPMENT PROMPT — LIBRIX
## AI-POWERED LIBRARY MANAGEMENT SYSTEM
### Professional College Skill Lab Project

You are acting as a complete senior software development team consisting of:

1. A Senior Software Architect.
2. A Senior Python Developer.
3. A Streamlit Application Specialist.
4. A SQLite Database Engineer.
5. A Premium UI/UX Designer.
6. A Software Testing and Quality Assurance Engineer.
7. A Technical Documentation Specialist.

Your task is to design, develop, test and document a complete, professional-looking Library Management System named **LIBRIX — Smart Library Management System**.

This is an academic project for a college Skill Lab course. The application will be evaluated on prompt engineering, database design, working functionality, documentation and screenshot evidence.

I do NOT want a basic college-level CRUD application with an ordinary Streamlit interface.

I want a polished, modern, visually impressive, fully functional prototype that demonstrates professional software engineering practices while remaining simple, reliable and easy to explain during a college presentation.

You must prioritize correctness, completeness, visual quality and reliability over unnecessary complexity.

---

# PART 1 — UNDERSTAND THE PROBLEM STATEMENT

## Business Scenario

ABC Engineering College has a library containing hundreds of books across categories such as:

- Programming
- Artificial Intelligence
- Data Science
- Mathematics
- Electronics
- Management

Currently, librarians maintain book records manually using spreadsheets.

As the library grows, managing inventory becomes difficult. Librarians need a centralized application to:

- Record new books.
- View all available books.
- Identify books with the highest stock.
- Calculate total available book copies.
- Analyze category-wise inventory distribution.

We are developing LIBRIX to solve these problems.

## Primary Objective

Build a Library Management System using Python, Streamlit and SQLite.

The application must store information persistently in a local SQLite database named:

library.db

All important statistics must be calculated from the actual SQLite database, not hardcoded values or temporary Python lists.

---

# PART 2 — STRICT TECHNOLOGY REQUIREMENTS

Use the following technology stack:

- Programming Language: Python
- Frontend and Application Framework: Streamlit
- Database: SQLite
- Database Library: Python sqlite3
- Data Visualization: Plotly or Streamlit's native charting capabilities
- Data Manipulation: Pandas only where useful
- Environment: Python virtual environment (venv)

Do not replace Streamlit with Flask, Django, React, Next.js or any other framework.

Do not replace SQLite with MongoDB, MySQL, PostgreSQL, Firebase or any cloud database.

The application must work locally on a Windows computer.

Keep dependencies lightweight and installation straightforward.

---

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

# PART 4 — FUNCTIONAL REQUIREMENTS

Every mandatory feature below must be implemented completely.

## FEATURE 1: ADD BOOK

Create an attractive Add Book interface.

Input fields:

1. Book Title
2. Author Name
3. Category
4. Available Copies

Category options:

- Programming
- Artificial Intelligence
- Data Science
- Mathematics
- Electronics
- Management

Requirements:

- Book title cannot be empty.
- Author name cannot be empty.
- Category must be selected.
- Available copies must be a non-negative integer.
- Reject invalid input with clear error messages.
- Prevent accidental duplicate records where appropriate, but do not prevent the library from storing different editions or records with the same title.
- Store records directly in SQLite.
- Display a professional success notification after insertion.
- Update dashboard statistics immediately after a successful insertion.
- Clear or reset the form after successful submission.

The insertion must be persistent.

## FEATURE 2: VIEW BOOKS

Create a dedicated Book Inventory page.

Display all books retrieved directly from SQLite.

Show these columns:

- Book ID
- Book Title
- Author Name
- Category
- Available Copies

Enhancements:

- Search by book title.
- Search by author name.
- Filter by category.
- Sort by available copies.
- Display total number of matching records.
- Show an attractive empty state when no records exist.
- Make the table readable and responsive.

All filtering must operate on real database records.

## FEATURE 3: TOTAL BOOKS

Implement a total inventory calculation.

IMPORTANT DISTINCTION:

The total number of books means the SUM of available_copies across all records, not the number of rows in the database.

For example:

Book A = 10 copies
Book B = 20 copies
Book C = 15 copies

Total Available Books = 45.

Also calculate and display the total number of unique book records separately.

Use SQL aggregation wherever possible.

Display the result prominently on the dashboard.

## FEATURE 4: MOST AVAILABLE BOOK

Identify the book record having the maximum available_copies.

Display:

- Book title.
- Author name.
- Category.
- Available copies.

Use an SQL query with ORDER BY and LIMIT.

Handle ties sensibly by displaying all tied books or clearly indicating the selected highest-stock record.

If the database is empty, show an appropriate empty state.

## FEATURE 5: CATEGORY SUMMARY

Calculate the inventory distribution category-wise.

For each category, display:

- Category name.
- Number of unique book records.
- Total available copies.

Use SQL GROUP BY.

Display the information using:

1. A clean category summary table.
2. A visually attractive bar chart or donut chart.
3. Appropriate labels and legends.

All statistics must be calculated dynamically from SQLite.

---

# PART 5 — ADDITIONAL FEATURES TO MAKE THE PROJECT STAND OUT

These are enhancements that must complement the five mandatory requirements.

Do not let them compromise the core application.

## 1. Professional Dashboard

Create a comprehensive dashboard showing:

- Total available copies.
- Total unique book records.
- Total categories represented.
- Most available book.
- Recent additions.
- Category-wise inventory distribution.
- Top five most stocked books.
- Low-stock books.

Define low stock consistently, for example, books with 1–5 available copies. Clearly label this as an application-defined threshold.

## 2. Advanced Book Search

Provide an interactive search interface that supports:

- Book title search.
- Author search.
- Category filtering.

Search should be case-insensitive.

## 3. Inventory Insights

Create an analytics section displaying:

- Category-wise inventory.
- Highest-stock category.
- Lowest-stock category, excluding categories with zero inventory if appropriate.
- Top five books by available copies.
- Percentage contribution of each category to total available copies.

Handle zero-total-inventory cases safely.

## 4. Recent Additions

Display the latest added book records using book_id in descending order.

Do not add a timestamp column because the required database schema must remain unchanged.

## 5. Low-Stock Indicators

Show a clear visual indicator for books having very few available copies.

For example:

- 0 copies: Out of Stock.
- 1–5 copies: Low Stock.
- More than 5 copies: In Stock.

These are calculated display statuses, not additional database columns.

## 6. CSV Export

Allow the librarian to download the complete inventory as a CSV file.

The export must contain actual database records.

If there are no records, handle the situation gracefully.

---

# PART 6 — PREMIUM UI/UX DESIGN

THIS SECTION IS EXTREMELY IMPORTANT.

The application must look like a professionally designed SaaS product, not a default Streamlit demo.

## Product Identity

Product name: LIBRIX

Subtitle: Smart Library Management System

Tagline:

"Every Book. Every Record. One Intelligent Library."

## Design Direction

Create a sophisticated, modern library-management interface.

Visual direction:

- Premium dark navy and deep purple aesthetic.
- Subtle violet and electric-blue gradients.
- Carefully designed cards.
- Glass-inspired surfaces where appropriate.
- Elegant typography.
- Professional spacing.
- Smooth visual transitions where supported.
- Clean iconography.
- Modern data visualizations.
- Consistent visual hierarchy.

Avoid:

- Default Streamlit appearance.
- Plain white background with ordinary tables.
- Excessive gradients.
- Too many bright colors.
- Unnecessary animations.
- Cluttered dashboards.
- Generic AI-generated-looking interfaces.
- Excessive emojis.
- Oversized text.

Use custom CSS injected through Streamlit where appropriate.

Use Lucide-style icons or a consistent icon library.

Ensure the application remains responsive on different screen sizes.

## Application Layout

Create a professional sidebar containing:

- LIBRIX logo/branding.
- Dashboard.
- Add Book.
- Book Inventory.
- Analytics.
- Database Status.

The sidebar should look polished and maintain consistent styling.

## Dashboard Design

The dashboard should contain:

1. A premium welcome/header section.
2. Inventory KPI cards.
3. Most available book highlight.
4. Category distribution chart.
5. Top five stocked books.
6. Recently added books.
7. Low-stock overview.

Cards should have consistent dimensions, subtle borders, appropriate icons and clean typography.

## Add Book Page

Use a properly structured form with clear labels, input validation, category selection and an attractive submission button.

## Inventory Page

Use a well-designed table with readable columns, category indicators and search/filter controls.

## Analytics Page

Use professional charts with appropriate legends, labels and tooltips.

## Database Status

Provide a simple database information section showing:

- Database name.
- Database connection status.
- Table name.
- Number of records.

Do not expose unnecessary internal technical information.

---

# PART 7 — APPLICATION ARCHITECTURE

Do not write the entire project in one Python file.

Use a clean and maintainable project structure.

Suggested structure:

```
LIBRIX/
│
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── pages/
│   ├── 1_Dashboard.py
│   ├── 2_Add_Book.py
│   ├── 3_Book_Inventory.py
│   ├── 4_Analytics.py
│   └── 5_Database_Status.py
│
├── utils/
│   ├── __init__.py
│   └── helpers.py
│
├── assets/
│   └── logo.png (only if required)
│
├── tests/
│   └── test_database.py
│
├── docs/
│   ├── project_report.md
│   ├── prompts_used.md
│   └── testing_report.md
│
└── library.db
```

You may improve this structure if there is a strong technical reason.

Keep the code modular, readable and easy for a student to understand.

Avoid unnecessary abstractions.

---

# PART 8 — RELIABILITY AND ERROR HANDLING

The application must:

- Handle an empty database.
- Handle invalid inputs.
- Handle SQLite connection errors.
- Prevent negative available copies.
- Avoid duplicate form submissions.
- Avoid SQL injection.
- Avoid crashes when statistics have no data.
- Display meaningful success and error messages.
- Refresh relevant statistics after adding records.
- Preserve database records after restarting Streamlit.

Use Streamlit session state only where genuinely necessary.

Avoid unnecessary reruns or state-management complexity.

---

# PART 9 — TESTING REQUIREMENTS

Create meaningful tests for the database operations.

At minimum, test:

1. Database creation.
2. Table creation.
3. Successful book insertion.
4. Retrieval of all books.
5. Total available copies calculation.
6. Identification of the most available book.
7. Category-wise aggregation.
8. Handling of an empty database.
9. Validation of negative copies.
10. Handling of books with zero copies.

Use a temporary test database so that testing never damages the actual library.db.

Provide clear instructions for running tests.

Do not claim tests passed unless you actually execute them and verify the results.

---

# PART 10 — SAMPLE DATA

Provide an optional sample-data insertion script.

Use realistic example records from the six specified categories.

Include at least 12–15 sample books so the dashboard and analytics look meaningful during the video demonstration.

Do not automatically insert duplicate sample records every time the application launches.

Provide a safe way to populate a fresh database for demonstration purposes.

Clearly explain how to start with an empty database if required.

---

# PART 11 — DOCUMENTATION

Create complete documentation.

## A. README.md

Include:

1. Project title.
2. Project overview.
3. Problem statement.
4. Objectives.
5. Features implemented.
6. Technology stack.
7. Project folder structure.
8. Database schema.
9. Installation instructions.
10. Virtual environment setup.
11. Dependency installation.
12. Application execution instructions.
13. Sample data instructions.
14. Testing instructions.
15. Screenshots section.
16. Future scope.
17. Conclusion.

Installation commands must work on Windows PowerShell.

## B. Project Report

Create docs/project_report.md.

Include:

1. Title page information placeholders.
2. Abstract.
3. Problem statement.
4. Objectives.
5. Existing system and its limitations.
6. Proposed system.
7. System requirements.
8. Technology stack.
9. System architecture.
10. Database design.
11. Database table description.
12. Functional requirements.
13. Feature implementation details.
14. Screenshots placeholders.
15. Testing performed.
16. Results.
17. Learning outcomes.
18. Future enhancements.
19. Conclusion.

Use formal but understandable academic language.

Do not invent student names, roll numbers, faculty names or test results.

## C. Prompt Engineering Documentation

Create docs/prompts_used.md.

Document the actual prompts used during development.

Organize them into:

- Prompt 1: Requirement Analysis.
- Prompt 2: Database Design.
- Prompt 3: Application Architecture.
- Prompt 4: Core Application Development.
- Prompt 5: UI/UX Enhancement.
- Prompt 6: Testing and Debugging.
- Prompt 7: Documentation Generation.
- Prompt 8: Final Quality Assurance.

IMPORTANT:

Do not falsely claim that a prompt was used if it was not actually used.

Record the prompts from the real development process and maintain a clear distinction between the original master prompt and subsequent improvement prompts.

## D. Testing Report

Create docs/testing_report.md.

Include:

- Test case ID.
- Test description.
- Input.
- Expected output.
- Actual output.
- Pass/Fail status.

Only mark tests as passed after executing them.

---

# PART 12 — SCREENSHOT EVIDENCE

The college explicitly requires the following evidence:

1. SQLite database successfully created.
2. Record added successfully.
3. View records page.
4. Summary calculation.
5. Category/status summary.

Ensure the application and documentation make it easy to capture these screenshots.

Also provide a screenshot checklist in the README.

Do not create fake screenshots or pretend that an unexecuted feature works.

---

# PART 13 — DEVELOPMENT WORKFLOW

Follow this exact workflow.

PHASE 1: REQUIREMENT ANALYSIS

First, analyze the complete requirements.

Identify:
- Mandatory requirements.
- Additional enhancements.
- Database requirements.
- UI requirements.
- Testing requirements.
- Documentation requirements.

Present a concise implementation plan.

PHASE 2: DATABASE DESIGN

Design the SQLite database.

Explain the schema, constraints and SQL queries required for the five mandatory features.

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

PHASE 4: UI REFINEMENT

Inspect the interface and improve:
- Spacing.
- Typography.
- Alignment.
- Cards.
- Sidebar.
- Charts.
- Tables.
- Responsiveness.
- Consistency.

PHASE 5: TESTING

Run the application and execute the database tests.

Fix all errors before declaring the project complete.

PHASE 6: DOCUMENTATION

Generate README, project report, prompts_used and testing report.

PHASE 7: FINAL QUALITY AUDIT

Compare the completed application against every mandatory college requirement.

Provide a requirement checklist with:
- Requirement.
- Implementation location.
- Verification method.
- Status.

---

# PART 14 — IMPORTANT DEVELOPMENT RULES

1. Do not skip any mandatory requirement.
2. Do not provide only code snippets. Create the actual project files.
3. Do not leave TODO comments or incomplete implementations.
4. Do not hardcode dashboard statistics.
5. Do not use fake database operations.
6. Do not store application records only in session state.
7. SQLite must be the actual persistent data source.
8. Do not add unnecessary frameworks.
9. Do not overcomplicate the application.
10. Do not sacrifice functionality for visual design.
11. Do not sacrifice visual quality for a basic functional implementation.
12. Ensure every navigation item works.
13. Ensure all database calculations are accurate.
14. Ensure all commands are compatible with Windows PowerShell.
15. Keep code understandable enough for a college student to explain during a viva.

If any requirement is ambiguous, make the simplest technically correct decision and document that decision.

If a technical limitation prevents a requested visual effect, implement the closest reliable alternative rather than breaking the application.

---

# PART 15 — FINAL DEFINITION OF DONE

The project is complete only when:

- [ ] Python application runs successfully.
- [ ] Virtual environment setup is documented.
- [ ] SQLite library.db is created.
- [ ] Required books table exists.
- [ ] All five mandatory features work.
- [ ] Books are persistently stored.
- [ ] Dashboard statistics are dynamically calculated.
- [ ] Search and category filtering work.
- [ ] Charts show actual database data.
- [ ] Empty database is handled correctly.
- [ ] Sample data can be populated safely.
- [ ] CSV export works.
- [ ] Database tests execute successfully.
- [ ] README is complete.
- [ ] Project report is complete.
- [ ] Actual prompts are documented.
- [ ] Testing report is complete.
- [ ] All five mandatory screenshot evidence items can be captured.
- [ ] No major runtime errors remain.

---

# FINAL INSTRUCTION

Think like a senior engineer building a product that will be evaluated by professors and demonstrated in front of an audience.

Do not rush into generating code without understanding the requirements.

Start with requirement analysis, then database design, then implementation.

Use your available coding capabilities to create, inspect, run and test the actual project files.

I expect a complete, polished and working application, not merely a suggested architecture or a collection of code snippets.

The final result should feel like a real library inventory management product that could genuinely be used by ABC Engineering College.

Begin with PHASE 1: REQUIREMENT ANALYSIS.
