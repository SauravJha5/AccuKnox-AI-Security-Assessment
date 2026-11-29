import csv
import sqlite3
from pathlib import Path
from typing import List, Tuple

CSV_FILE_PATH = "users.csv"
DB_PATH = "users_directory.db"


def create_users_table(db_path: str) -> None:
    """Create the users table with unique email constraint."""
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            )
        """)
        conn.commit()


def parse_and_validate_csv(csv_path: str) -> List[Tuple[str, str]]:
    """Read CSV rows, sanitize fields, and validate email structure."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found at: {csv_path}")

    valid_rows: List[Tuple[str, str]] = []
    with path.open(mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for line_num, row in enumerate(reader, start=2):
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()

            if not name or "@" not in email or "." not in email.split("@")[-1]:
                print(f"[Skipped Row {line_num}] Invalid data: name='{name}', email='{email}'")
                continue

            valid_rows.append((name, email))

    return valid_rows


def bulk_insert_users(db_path: str, users: List[Tuple[str, str]]) -> int:
    """Insert validated user records into SQLite inside a single transaction."""
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.executemany(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
            users,
        )
        conn.commit()
        return cursor.rowcount


if __name__ == "__main__":
    # Create a sample CSV if one doesn't exist yet for quick testing
    if not Path(CSV_FILE_PATH).exists():
        with open(CSV_FILE_PATH, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["name", "email"])
            writer.writerow(["Saurav Kumar Jha", "saurav@example.com"])
            writer.writerow(["Ananya Sharma", "ananya.sharma@example.org"])

    create_users_table(DB_PATH)
    cleaned_users = parse_and_validate_csv(CSV_FILE_PATH)
    inserted_count = bulk_insert_users(DB_PATH, cleaned_users)
    print(f"Successfully imported {inserted_count} new user records into '{DB_PATH}'.")