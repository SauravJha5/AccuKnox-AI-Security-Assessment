import sqlite3
import requests
from typing import List, Dict, Any

# Real public API endpoint (Open Library)
API_URL = "https://openlibrary.org/subjects/programming.json?limit=5"
DB_NAME = "books_catalog.db"


def init_db(db_path: str) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                publication_year INTEGER,
                UNIQUE(title, author)
            )
        """)
        conn.commit()


def fetch_books(url: str) -> List[Dict[str, Any]]:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    works = response.json().get("works", [])
    
    books = []
    for item in works:
        authors = item.get("authors", [])
        author_name = authors[0]["name"] if authors else "Unknown Author"
        books.append({
            "title": item.get("title", "Unknown Title"),
            "author": author_name,
            "publication_year": item.get("first_publish_year")
        })
    return books


def store_books(db_path: str, books: List[Dict[str, Any]]) -> None:
    with sqlite3.connect(db_path) as conn:
        records = [(b["title"], b["author"], b["publication_year"]) for b in books]
        conn.executemany(
            "INSERT OR IGNORE INTO books (title, author, publication_year) VALUES (?, ?, ?)",
            records,
        )
        conn.commit()


def display_books(db_path: str) -> None:
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute("SELECT id, title, author, publication_year FROM books").fetchall()
        print(f"\n{'ID':<4} {'Title':<42} {'Author':<25} {'Year':<6}")
        print("-" * 80)
        for row in rows:
            print(f"{row[0]:<4} {row[1][:40]:<42} {row[2][:23]:<25} {str(row[3]):<6}")


if __name__ == "__main__":
    init_db(DB_NAME)
    books_data = fetch_books(API_URL)
    store_books(DB_NAME, books_data)
    display_books(DB_NAME)