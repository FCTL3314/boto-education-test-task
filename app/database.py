import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent.parent / "db" / "urls.db"


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                original_url TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_code ON urls(code)
        """)

        conn.commit()


@contextmanager
def get_db_connection():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def create_url(code: str, original_url: str) -> dict:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        now = datetime.now(UTC).isoformat()

        cursor.execute(
            "INSERT INTO urls (code, original_url, created_at) VALUES (?, ?, ?)",
            (code, original_url, now),
        )
        conn.commit()

        cursor.execute("SELECT * FROM urls WHERE code = ?", (code,))
        row = cursor.fetchone()

        return dict(row)


def get_url_by_code(code: str) -> Optional[dict]:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM urls WHERE code = ?", (code,))
        row = cursor.fetchone()

        return dict(row) if row else None


def update_url(code: str, new_url: str) -> Optional[dict]:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        now = datetime.now(UTC).isoformat()

        cursor.execute(
            "UPDATE urls SET original_url = ?, updated_at = ? WHERE code = ?",
            (new_url, now, code),
        )
        conn.commit()

        if cursor.rowcount == 0:
            return None

        cursor.execute("SELECT * FROM urls WHERE code = ?", (code,))
        row = cursor.fetchone()

        return dict(row)


def delete_url(code: str) -> bool:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM urls WHERE code = ?", (code,))
        conn.commit()

        return cursor.rowcount > 0


def code_exists(code: str) -> bool:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM urls WHERE code = ? LIMIT 1", (code,))
        return cursor.fetchone() is not None
