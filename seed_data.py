"""
seed_data.py - optional sample data for demonstrations.

Usage (from the LIBRIX folder, with the virtual environment active):
    python seed_data.py

Sample books are inserted ONLY when the books table is empty, so running this
script twice never creates duplicate records. The app never runs it
automatically. To start again with an empty library, stop the app and delete
library.db (see README.md).
"""

import database as db

# (book_title, author_name, category, available_copies)
SAMPLE_BOOKS = [
    ("Python Crash Course", "Eric Matthes", "Programming", 18),
    ("Clean Code", "Robert C. Martin", "Programming", 12),
    ("Introduction to Algorithms", "Thomas H. Cormen", "Programming", 9),
    ("Artificial Intelligence: A Modern Approach", "Stuart Russell", "Artificial Intelligence", 14),
    ("Deep Learning", "Ian Goodfellow", "Artificial Intelligence", 7),
    ("Hands-On Machine Learning", "Aurelien Geron", "Artificial Intelligence", 22),
    ("Python for Data Analysis", "Wes McKinney", "Data Science", 15),
    ("The Elements of Statistical Learning", "Trevor Hastie", "Data Science", 4),
    ("Data Science from Scratch", "Joel Grus", "Data Science", 10),
    ("Higher Engineering Mathematics", "B. S. Grewal", "Mathematics", 25),
    ("Linear Algebra and Its Applications", "Gilbert Strang", "Mathematics", 8),
    ("Discrete Mathematics and Its Applications", "Kenneth H. Rosen", "Mathematics", 3),
    ("Microelectronic Circuits", "Adel S. Sedra", "Electronics", 11),
    ("The Art of Electronics", "Paul Horowitz", "Electronics", 2),
    ("Digital Design", "M. Morris Mano", "Electronics", 0),
    ("Principles of Management", "Harold Koontz", "Management", 13),
    ("The Lean Startup", "Eric Ries", "Management", 5),
]


def seed_sample_data(db_path=None):
    """
    Insert SAMPLE_BOOKS into an empty database.
    Returns the number of books inserted (0 if the table already had records).
    """
    db.init_db(db_path)
    if db.get_total_records(db_path) > 0:
        return 0
    for title, author, category, copies in SAMPLE_BOOKS:
        db.add_book(title, author, category, copies, db_path=db_path)
    return len(SAMPLE_BOOKS)


if __name__ == "__main__":
    inserted = seed_sample_data()
    if inserted:
        print(f"Added {inserted} sample books to {db.DB_NAME}.")
    else:
        print(f"{db.DB_NAME} already contains books, so no sample data was added "
              "(this prevents duplicates).")
