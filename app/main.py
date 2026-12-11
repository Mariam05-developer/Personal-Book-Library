"""The FastAPI app: REST API routes and the static frontend."""

from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from . import database
from .schemas import Book

app = FastAPI(title="Personal Book Library")
database.init_db()


@app.get("/api/books")
def list_books(
    search: str = "",
    status: str = "",
    genre: str = "",
    min_rating: int = 0,
    sort: Literal["newest", "title", "author", "rating", "year"] = "newest",
):
    return database.get_books(search, status, genre, min_rating, sort)


@app.get("/api/books/{book_id}")
def get_book(book_id: int):
    book = database.get_book(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.post("/api/books", status_code=201)
def create_book(book: Book):
    return database.add_book(book.model_dump())


@app.put("/api/books/{book_id}")
def update_book(book_id: int, book: Book):
    updated = database.update_book(book_id, book.model_dump())
    if updated is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return updated


@app.delete("/api/books/{book_id}", status_code=204)
def delete_book(book_id: int):
    if not database.delete_book(book_id):
        raise HTTPException(status_code=404, detail="Book not found")


@app.get("/api/genres")
def list_genres():
    return database.get_genres()


@app.get("/api/stats")
def get_stats():
    return database.get_stats()


# This has to be last, otherwise it would catch the /api routes too.
app.mount("/", StaticFiles(directory="static", html=True), name="static")
