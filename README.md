# Personal Book Library

A web app for keeping track of the books I want to read, am reading, and have finished.

Built with Python, FastAPI, SQLite, HTML, CSS and JavaScript.

## Features

- Add, edit and delete books
- Track reading status, ratings (1-5) and reviews
- Search, filter and sort the collection
- Basic reading statistics

## How to run

Requires Python 3.10 or newer. Run these in PowerShell from the project folder (on macOS/Linux use `.venv/bin/python`).

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The third command adds sample books and is optional. Then open http://127.0.0.1:8000. FastAPI also makes API docs at http://127.0.0.1:8000/docs.

Books are saved in `library.db`.

## API

| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/books` | List books (`search`, `status`, `genre`, `min_rating`, `sort`) |
| GET | `/api/books/{id}` | Get one book |
| POST | `/api/books` | Add a book |
| PUT | `/api/books/{id}` | Update a book |
| DELETE | `/api/books/{id}` | Delete a book |
| GET | `/api/genres` | List genres |
| GET | `/api/stats` | Counts and average rating |

## Files

- `app/main.py` - API routes
- `app/database.py` - SQL queries
- `app/schemas.py` - input validation
- `static/` - frontend
- `tests/` - API tests

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Possible improvements

- User accounts
- Look up book details by ISBN
- Pagination for large libraries
