"""
helpers.py - small, UI-independent helper functions used by the pages.
They contain no Streamlit code, so they are easy to test and explain.
"""

import pandas as pd

from database import LOW_STOCK_THRESHOLD

DISPLAY_COLUMNS = {
    "book_id": "Book ID",
    "book_title": "Book Title",
    "author_name": "Author Name",
    "category": "Category",
    "available_copies": "Available Copies",
}


def stock_status(copies, threshold=LOW_STOCK_THRESHOLD):
    """Calculated display status. This is NOT stored in the database."""
    if copies <= 0:
        return "Out of Stock"
    if copies <= threshold:
        return "Low Stock"
    return "In Stock"


def books_to_dataframe(books, with_status=True):
    """Convert a list of book dictionaries into a DataFrame with readable headers."""
    df = pd.DataFrame(books, columns=list(DISPLAY_COLUMNS))
    df = df.rename(columns=DISPLAY_COLUMNS)
    if with_status:
        df["Stock Status"] = [stock_status(c) for c in df["Available Copies"]]
    return df


def books_to_csv_bytes(books):
    """
    CSV export of real database records. ``utf-8-sig`` adds a byte-order mark so
    Microsoft Excel on Windows opens special characters correctly.
    """
    df = books_to_dataframe(books, with_status=False)
    return df.to_csv(index=False).encode("utf-8-sig")


def add_percentages(category_summary):
    """
    Add each category's share of total copies. Returns 0.0 for every category
    when the total is zero, so we never divide by zero.
    """
    total = sum(row["total_copies"] for row in category_summary)
    result = []
    for row in category_summary:
        share = (row["total_copies"] / total * 100) if total > 0 else 0.0
        result.append({**row, "percentage": round(share, 1)})
    return result


def highest_and_lowest_category(category_summary):
    """
    Highest-stock and lowest-stock categories.
    The lowest ignores categories whose total inventory is zero.
    Returns (None, None) when there is nothing to compare.
    """
    if not category_summary:
        return None, None
    highest = max(category_summary, key=lambda r: (r["total_copies"], r["book_records"]))
    if highest["total_copies"] == 0:
        highest = None
    stocked = [r for r in category_summary if r["total_copies"] > 0]
    lowest = min(stocked, key=lambda r: (r["total_copies"], r["book_records"])) if stocked else None
    return highest, lowest


def format_number(value):
    """1234 -> '1,234'."""
    return f"{int(value):,}"
