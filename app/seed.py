"""Adds some sample books. Run with: python -m app.seed"""

from . import database
from .schemas import Book

SAMPLE_BOOKS = [
    Book(title="Dune", author="Frank Herbert", genre="Science Fiction", year=1965,
         status="finished", rating=5, review="Politics, ecology and sandworms."),
    Book(title="Pride and Prejudice", author="Jane Austen", genre="Classic", year=1813,
         status="finished", rating=4, review="Funnier than I expected."),
    Book(title="The Pragmatic Programmer", author="David Thomas and Andrew Hunt",
         genre="Programming", year=1999, status="reading"),
    Book(title="The Left Hand of Darkness", author="Ursula K. Le Guin",
         genre="Science Fiction", year=1969),
    Book(title="Educated", author="Tara Westover", genre="Memoir", year=2018),
]

database.init_db()

if database.get_books():
    print("The library already has books, so nothing was added.")
else:
    for book in SAMPLE_BOOKS:
        database.add_book(book.model_dump())
    print(f"Added {len(SAMPLE_BOOKS)} sample books.")
