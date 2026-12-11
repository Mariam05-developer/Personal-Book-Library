import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app

client = TestClient(app)


# Runs before every test so each one starts with an empty database
@pytest.fixture(autouse=True)
def empty_database(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()


def add_book(title="Dune", author="Frank Herbert", **fields):
    response = client.post("/api/books", json={"title": title, "author": author, **fields})
    assert response.status_code == 201
    return response.json()


def get_titles(**params):
    books = client.get("/api/books", params=params).json()
    return [book["title"] for book in books]


def test_add_book():
    book = add_book()

    assert book["title"] == "Dune"
    assert book["status"] == "to_read"
    assert client.get(f"/api/books/{book['id']}").json() == book


def test_invalid_book_is_rejected():
    for bad_fields in [{"title": "  "}, {"rating": 6}, {"status": "lost"}]:
        book = {"title": "Dune", "author": "Frank Herbert", **bad_fields}
        assert client.post("/api/books", json=book).status_code == 422

    assert get_titles() == []


def test_update_book():
    book = add_book()
    book["status"] = "finished"
    book["rating"] = 5

    response = client.put(f"/api/books/{book['id']}", json=book)

    assert response.status_code == 200
    assert response.json() == book


def test_delete_book():
    book = add_book()

    assert client.delete(f"/api/books/{book['id']}").status_code == 204
    assert client.get(f"/api/books/{book['id']}").status_code == 404


def test_missing_book():
    assert client.get("/api/books/99").status_code == 404
    assert client.delete("/api/books/99").status_code == 404
    assert client.put("/api/books/99", json={"title": "A", "author": "B"}).status_code == 404


def test_search_and_filters():
    add_book(genre="Science Fiction", status="finished", rating=5)
    add_book(title="Emma", author="Jane Austen", genre="Classic", status="reading", rating=3)

    assert get_titles(search="herbert") == ["Dune"]
    assert get_titles(status="reading") == ["Emma"]
    assert get_titles(genre="classic") == ["Emma"]
    assert get_titles(min_rating=4) == ["Dune"]


def test_sorting():
    add_book(title="B", rating=5)
    add_book(title="A")

    assert get_titles() == ["A", "B"]  # newest first
    assert get_titles(sort="title") == ["A", "B"]
    assert get_titles(sort="rating") == ["B", "A"]  # unrated goes last
    assert client.get("/api/books?sort=bad").status_code == 422


def test_stats_and_genres():
    add_book(genre="Fantasy", status="finished", rating=5)
    add_book(genre="fantasy", status="finished", rating=4)

    stats = client.get("/api/stats").json()
    assert stats["total"] == 2
    assert stats["finished"] == 2
    assert stats["average_rating"] == 4.5
    assert len(client.get("/api/genres").json()) == 1
