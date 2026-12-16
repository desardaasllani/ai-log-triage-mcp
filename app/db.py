import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "logs.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                level TEXT NOT NULL,
                endpoint TEXT NOT NULL,
                status_code INTEGER NOT NULL,
                message TEXT NOT NULL
            )
            """
        )
        conn.commit()


def insert_log(level: str, endpoint: str, status_code: int, message: str, timestamp: str | None = None) -> None:
    ts = timestamp or datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO logs (timestamp, level, endpoint, status_code, message) VALUES (?, ?, ?, ?, ?)",
            (ts, level, endpoint, status_code, message),
        )
        conn.commit()


def fetch_recent_errors(limit: int = 10) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT timestamp, level, endpoint, status_code, message
            FROM logs
            WHERE status_code >= 400 OR level = 'ERROR'
            ORDER BY timestamp DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]
