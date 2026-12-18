import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("usage.db")


def _today_key() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS daily_downloads (
                user_id INTEGER NOT NULL,
                day_key TEXT NOT NULL,
                count INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, day_key)
            )
            """
        )
        conn.commit()


def get_remaining(user_id: int, limit: int) -> int:
    init_db()
    day_key = _today_key()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT count FROM daily_downloads WHERE user_id = ? AND day_key = ?",
            (user_id, day_key),
        ).fetchone()
    used = row[0] if row else 0
    return max(0, limit - used)


def consume_quota(user_id: int, limit: int) -> tuple[bool, int]:
    """
    يرجع (مسموح, المتبقي_بعد_الخصم).
    لو وصل للحد يرجع (False, 0).
    """
    init_db()
    day_key = _today_key()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT count FROM daily_downloads WHERE user_id = ? AND day_key = ?",
            (user_id, day_key),
        ).fetchone()
        used = row[0] if row else 0

        if used >= limit:
            conn.commit()
            return False, 0

        new_used = used + 1
        conn.execute(
            """
            INSERT INTO daily_downloads (user_id, day_key, count)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, day_key) DO UPDATE SET count = excluded.count
            """,
            (user_id, day_key, new_used),
        )
        conn.commit()
        return True, max(0, limit - new_used)