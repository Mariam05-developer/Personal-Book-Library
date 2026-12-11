"""All of the SQLite code for the app."""

import sqlite3

DB_PATH = "library.db"

# The only sort options allowed. The ORDER BY text always comes from here,
# never from the user.
SORT_OPTIONS = {
    "newest": "id DESC",
    "title": "title COLLATE NOCASE",
    "author": "author COLLATE NOCASE",
    "rating": "rating DESC",
    "year": "year DESC",
}


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us turn rows into dictionaries
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS books (
            id     INTEGER PRIMARY KEY AUTOINCREMENT,
            title  TEXT NOT NULL,
            author TEXT NOT NULL,
            genre  TEXT NOT NULL,
            year   INTEGER,
            status TEXT NOT NULL,
            rating INTEGER,
            review TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def get_books(search="", status="", genre="", min_rating=0, sort="newest"):
    query = "SELECT * FROM books WHERE 1=1"
    params = []

    if search:
        query += " AND (title LIKE ? OR author LIKE ? OR genre LIKE ? OR review LIKE ?)"
        params += [f"%{search}%"] * 4
    if status:
        query += " AND status = ?"
        params.append(status)
    if genre:
        query += " AND genre = ? COLLATE NOCASE"
        params.append(genre)
    if min_rating:
        query += " AND rating >= ?"
        params.append(min_rating)

    query += " ORDER BY " + SORT_OPTIONS[sort]

    conn = get_connection()
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_book(book_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    conn.close()
    if row is None:
        return None
    return dict(row)


def add_book(book):
    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO books (title, author, genre, year, status, rating, review)
        VALUES (:title, :author, :genre, :year, :status, :rating, :review)
        """,
        book,
    )
    conn.commit()
    conn.close()
    return get_book(cursor.lastrowid)


def update_book(book_id, book):
    conn = get_connection()
    conn.execute(
        """
        UPDATE books
        SET title = :title, author = :author, genre = :genre, year = :year,
            status = :status, rating = :rating, review = :review
        WHERE id = :id
        """,
        {**book, "id": book_id},
    )
    conn.commit()
    conn.close()
    return get_book(book_id)


def delete_book(book_id):
    conn = get_connection()
    cursor = conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()
    return cursor.rowcount > 0


def get_genres():
    conn = get_connection()
    rows = conn.execute(
        "SELECT DISTINCT genre COLLATE NOCASE AS genre FROM books "
        "WHERE genre != '' ORDER BY genre"
    ).fetchall()
    conn.close()
    return [row["genre"] for row in rows]


def get_stats():
    books = get_books()
    ratings = [book["rating"] for book in books if book["rating"]]

    stats = {"total": len(books), "to_read": 0, "reading": 0, "finished": 0}
    for book in books:
        stats[book["status"]] += 1

    stats["average_rating"] = round(sum(ratings) / len(ratings), 1) if ratings else None
    return stats
